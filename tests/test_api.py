"""
API tests for the FastAPI backend.

The heavy parts (retrieval, Groq generation, scoring) are replaced with fakes,
so these tests check what the API itself is responsible for: request
validation, the response contract, logging to SQLite, and the notes,
diagnostics, evaluate and recommendation endpoints.
"""
import pytest

from helpers import install_stub_module, make_pipeline_result, make_verse

QUESTION = "What does the Gita say about performing duty without attachment?"


@pytest.fixture
def pipeline(monkeypatch, fresh_db):
    """
    Replace the real RAG pipeline and relevancy scorer with fakes.
    Set `pipeline.result` to control what the next query returns;
    `pipeline.calls` records the arguments the route passed in.
    """

    class FakePipeline:
        def __init__(self):
            self.result = make_pipeline_result()
            self.calls = []
            self.error = None
            self.relevancy = 0.8

    fake = FakePipeline()

    def fake_run_pipeline(query, use_arr, top_k):
        fake.calls.append({"query": query, "use_arr": use_arr, "top_k": top_k})
        if fake.error:
            raise fake.error
        return fake.result

    monkeypatch.setattr("eval.adaptive_retrieval.run_pipeline", fake_run_pipeline)
    monkeypatch.setattr(
        "eval.ragas_scorer.score_answer_relevancy",
        lambda query, answer: fake.relevancy,
    )
    return fake


# ── POST /query ──────────────────────────────────────────────────────────────

def test_query_returns_the_full_response_contract(client, pipeline):
    response = client.post("/query", json={"query": QUESTION})

    assert response.status_code == 200
    body = response.json()
    assert body["query"] == QUESTION
    assert body["answer"].startswith("Act without attachment")
    assert body["cited_verses"] == ["BG_CH2_V47"]
    assert len(body["retrieved_verses"]) == 2
    assert body["retrieved_verses"][0]["verse_id"] == "BG_CH2_V47"
    assert body["ragas_scores"]["faithfulness"] == pytest.approx(0.9)
    assert body["ragas_scores"]["answer_relevancy"] == pytest.approx(0.8)
    assert body["ragas_scores"]["context_recall"] is None
    assert body["arr_triggered"] is False
    assert body["passes"] == 1
    assert body["prompt_tokens"] == 100
    assert body["completion_tokens"] == 40
    assert body["latency_ms"] >= 0
    assert body["query_id"]
    assert body["timestamp"]


def test_query_uses_documented_defaults(client, pipeline):
    client.post("/query", json={"query": QUESTION})
    assert pipeline.calls == [{"query": QUESTION, "use_arr": True, "top_k": 5}]


def test_query_forwards_top_k_and_arr_flag(client, pipeline):
    client.post("/query", json={"query": QUESTION, "top_k": 8, "use_arr": False})
    assert pipeline.calls == [{"query": QUESTION, "use_arr": False, "top_k": 8}]


def test_query_reports_when_arr_was_triggered(client, pipeline):
    pipeline.result = make_pipeline_result(
        arr_triggered=True, arr_expanded_k=10, passes=2, faithfulness_score=0.82
    )
    body = client.post("/query", json={"query": QUESTION}).json()
    assert body["arr_triggered"] is True
    assert body["arr_expanded_k"] == 10
    assert body["passes"] == 2


@pytest.mark.parametrize(
    "payload",
    [
        {},                                        # query is required
        {"query": "hi"},                           # shorter than 5 characters
        {"query": "x" * 501},                      # longer than 500 characters
        {"query": QUESTION, "top_k": 0},           # top_k must be at least 1
        {"query": QUESTION, "top_k": 16},          # top_k must be at most 15
        {"query": QUESTION, "top_k": "many"},      # wrong type
        {"query": QUESTION, "use_arr": "maybe"},   # wrong type
    ],
    ids=["missing", "too-short", "too-long", "top_k-zero", "top_k-16", "top_k-text", "arr-text"],
)
def test_query_rejects_invalid_requests(client, pipeline, payload):
    response = client.post("/query", json=payload)
    assert response.status_code == 422
    assert pipeline.calls == []  # bad input never reaches the pipeline


@pytest.mark.parametrize("length", [5, 500])
def test_query_accepts_boundary_lengths(client, pipeline, length):
    response = client.post("/query", json={"query": "q" * length})
    assert response.status_code == 200


@pytest.mark.parametrize("top_k", [1, 15])
def test_query_accepts_boundary_top_k(client, pipeline, top_k):
    response = client.post("/query", json={"query": QUESTION, "top_k": top_k})
    assert response.status_code == 200


def test_pipeline_failure_becomes_a_500_with_a_clear_message(client, pipeline):
    pipeline.error = RuntimeError("Groq is down")
    response = client.post("/query", json={"query": QUESTION})
    assert response.status_code == 500
    assert "Pipeline error" in response.json()["detail"]
    assert "Groq is down" in response.json()["detail"]


# ── GET /diagnostics/{query_id} ──────────────────────────────────────────────

def test_a_query_can_be_read_back_from_diagnostics(client, pipeline):
    pipeline.result = make_pipeline_result(
        arr_triggered=True, arr_expanded_k=10, passes=2, faithfulness_score=0.77
    )
    query_id = client.post("/query", json={"query": QUESTION}).json()["query_id"]

    response = client.get(f"/diagnostics/{query_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["query_id"] == query_id
    assert body["query"] == QUESTION
    assert body["ragas_scores"]["faithfulness"] == pytest.approx(0.77)
    assert body["ragas_scores"]["answer_relevancy"] == pytest.approx(0.8)
    assert body["arr_triggered"] is True
    assert body["arr_expanded_k"] == 10
    assert body["passes"] == 2
    assert [v["verse_id"] for v in body["retrieved_verses"]] == ["BG_CH2_V47", "BG_CH3_V19"]


def test_diagnostics_for_an_unknown_id_is_404(client, fresh_db):
    response = client.get("/diagnostics/does-not-exist")
    assert response.status_code == 404
    assert "does-not-exist" in response.json()["detail"]


# ── GET /evaluate ────────────────────────────────────────────────────────────

def test_evaluate_with_no_queries_returns_zeros(client, fresh_db):
    body = client.get("/evaluate").json()
    assert body == {
        "n_queries_evaluated": 0,
        "mean_faithfulness": 0.0,
        "mean_answer_relevancy": 0.0,
        "mean_context_recall": 0.0,
        "arr_trigger_rate": 0.0,
        "mean_latency_ms": 0.0,
    }


def test_evaluate_aggregates_the_logged_queries(client, pipeline):
    pipeline.result = make_pipeline_result(faithfulness_score=0.9)
    client.post("/query", json={"query": QUESTION})
    pipeline.result = make_pipeline_result(
        faithfulness_score=0.5, arr_triggered=True, arr_expanded_k=10, passes=2
    )
    client.post("/query", json={"query": QUESTION})

    body = client.get("/evaluate").json()

    assert body["n_queries_evaluated"] == 2
    assert body["mean_faithfulness"] == pytest.approx(0.7)
    assert body["mean_answer_relevancy"] == pytest.approx(0.8)
    assert body["arr_trigger_rate"] == pytest.approx(0.5)
    assert body["mean_latency_ms"] >= 0


# ── GET /health ──────────────────────────────────────────────────────────────

def test_health_reports_index_size_and_model(client, monkeypatch):
    install_stub_module(
        monkeypatch,
        "embed.chroma_index",
        index_stats=lambda: {"sanskrit_collection": 700, "english_collection": 700},
    )
    monkeypatch.setenv("LLM_MODEL", "test-model")

    body = client.get("/health").json()

    assert body["status"] == "ok"
    assert body["index_stats"] == {"sanskrit_collection": 700, "english_collection": 700}
    assert body["model"] == "test-model"


# ── /notes ───────────────────────────────────────────────────────────────────

def note_payload(**overrides):
    payload = {
        "user_email": "reader@example.com",
        "user_name": "Reader",
        "verse_id": "BG_CH2_V47",
        "chapter": 2,
        "verse": 47,
        "sanskrit": "कर्मण्येवाधिकारस्ते",
        "english": "You have a right to action alone.",
        "note_text": "Remember this before the exam.",
    }
    payload.update(overrides)
    return payload


def test_a_note_can_be_created_listed_and_deleted(client, fresh_db):
    created = client.post("/notes", json=note_payload())
    assert created.status_code == 200
    note = created.json()
    assert note["note_id"]
    assert note["note_text"] == "Remember this before the exam."
    assert note["chapter"] == 2 and note["verse"] == 47

    listed = client.get("/notes/reader@example.com").json()
    assert [n["note_id"] for n in listed] == [note["note_id"]]

    deleted = client.delete(f"/notes/{note['note_id']}")
    assert deleted.status_code == 200
    assert deleted.json() == {"deleted": note["note_id"]}
    assert client.get("/notes/reader@example.com").json() == []


def test_note_text_is_trimmed(client, fresh_db):
    note = client.post("/notes", json=note_payload(note_text="  spaced out  ")).json()
    assert note["note_text"] == "spaced out"


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_blank_notes_are_rejected(client, fresh_db, text):
    response = client.post("/notes", json=note_payload(note_text=text))
    assert response.status_code == 400
    assert client.get("/notes/reader@example.com").json() == []


def test_notes_are_private_to_each_user(client, fresh_db):
    client.post("/notes", json=note_payload(user_email="a@example.com", note_text="mine"))
    client.post("/notes", json=note_payload(user_email="b@example.com", note_text="theirs"))

    assert [n["note_text"] for n in client.get("/notes/a@example.com").json()] == ["mine"]
    assert [n["note_text"] for n in client.get("/notes/b@example.com").json()] == ["theirs"]
    assert client.get("/notes/nobody@example.com").json() == []


def test_deleting_an_unknown_note_is_404(client, fresh_db):
    assert client.delete("/notes/not-a-real-id").status_code == 404


def test_note_missing_required_fields_is_422(client, fresh_db):
    assert client.post("/notes", json={"note_text": "orphan"}).status_code == 422


# ── POST /recommendations ────────────────────────────────────────────────────

@pytest.fixture
def fake_retrieval(monkeypatch):
    """Stand in for retrieval.biencoder so no embedding model or ChromaDB is needed."""
    candidates = [
        make_verse(2, 47, "Act, but never claim the fruit of action (duty and karma).", similarity_score=0.91),
        make_verse(2, 48, "Stay steady in yoga and act.", similarity_score=0.88),   # same chapter as above
        make_verse(3, 19, "Do your duty without attachment.", similarity_score=0.85),
        make_verse(6, 5, "Lift the self by the self.", similarity_score=0.80),
        make_verse(12, 13, "One who hates no creature.", similarity_score=0.70),
    ]
    seen = {}

    def retrieve(text, top_k):
        seen["text"] = text
        seen["top_k"] = top_k
        return [dict(c) for c in candidates]

    install_stub_module(monkeypatch, "retrieval.biencoder", retrieve=retrieve)
    return seen


def test_recommendations_with_no_history_are_empty(client, fake_retrieval):
    response = client.post("/recommendations", json={"recent_queries": []})
    assert response.status_code == 200
    assert response.json() == []
    assert "text" not in fake_retrieval        # no search was run for an empty history


def test_recommendations_come_from_different_chapters(client, fake_retrieval):
    response = client.post(
        "/recommendations",
        json={"recent_queries": ["what is duty?"], "top_k": 3},
    )
    chapters = [r["chapter"] for r in response.json()]
    assert chapters == [2, 3, 6]               # chapter 2 appears once, not twice
    assert len(set(chapters)) == len(chapters)


def test_recommendations_use_only_the_last_three_queries(client, fake_retrieval):
    client.post(
        "/recommendations",
        json={"recent_queries": ["one", "two", "three", "four", "five"], "top_k": 3},
    )
    assert fake_retrieval["text"] == "three four five"
    assert fake_retrieval["top_k"] == 9        # asks for 3x so it can diversify


def test_recommendation_reason_mentions_a_shared_keyword(client, fake_retrieval):
    recs = client.post(
        "/recommendations",
        json={"recent_queries": ["tell me about duty"], "top_k": 1},
    ).json()
    assert "duty" in recs[0]["reason"]


def test_recommendations_respect_top_k(client, fake_retrieval):
    recs = client.post(
        "/recommendations",
        json={"recent_queries": ["karma"], "top_k": 2},
    ).json()
    assert len(recs) == 2
