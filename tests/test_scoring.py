"""
Tests for eval/ragas_scorer.py (the Groq-based faithfulness / relevancy judge)
and for the prompts that tell the generator how to behave.

A fake Groq client replaces the real one, so nothing here touches the network.
"""
import pytest

import eval.ragas_scorer as scorer
from generation.prompt_templates import SYSTEM_PROMPT, build_user_prompt
from helpers import install_stub_module, make_verse


@pytest.fixture
def fake_groq(monkeypatch):
    """
    Fake `groq.Groq`. Set `fake_groq.reply` to the text the "judge" returns,
    or `fake_groq.error` to make the call raise. `fake_groq.prompts` records
    what was sent.
    """

    class State:
        reply = "0.8"
        error = None
        prompts = []
        kwargs = []

    state = State()
    state.prompts = []
    state.kwargs = []

    class FakeMessage:
        def __init__(self, content):
            self.content = content

    class FakeChoice:
        def __init__(self, content):
            self.message = FakeMessage(content)

    class FakeResponse:
        def __init__(self, content):
            self.choices = [FakeChoice(content)]

    class FakeCompletions:
        def create(self, **kwargs):
            if state.error:
                raise state.error
            state.prompts.append(kwargs["messages"][0]["content"])
            state.kwargs.append(kwargs)
            return FakeResponse(state.reply)

    class FakeGroq:
        def __init__(self, api_key=None):
            self.chat = type("Chat", (), {"completions": FakeCompletions()})()

    install_stub_module(monkeypatch, "groq", Groq=FakeGroq)
    return state


# ── Parsing the judge's reply ────────────────────────────────────────────────

@pytest.mark.parametrize(
    "reply, expected",
    [
        ("0.85", 0.85),
        ("1", 1.0),
        ("0", 0.0),
        (" 0.5 \n", 0.5),
        ("1.7", 1.0),     # clamped down to 1
        ("-0.3", 0.0),    # clamped up to 0
    ],
)
def test_judge_reply_is_parsed_and_clamped_to_0_1(fake_groq, reply, expected):
    fake_groq.reply = reply
    assert scorer.score_faithfulness("q", "a", ["ctx"]) == pytest.approx(expected)


def test_judge_runs_deterministically(fake_groq):
    scorer.score_answer_relevancy("q", "a")
    assert fake_groq.kwargs[0]["temperature"] == 0.0
    assert fake_groq.kwargs[0]["max_tokens"] == 10


# ── What the judge is shown ──────────────────────────────────────────────────

def test_faithfulness_prompt_contains_question_answer_and_every_context(fake_groq):
    scorer.score_faithfulness(
        query="What is karma?",
        answer="Karma is action.",
        contexts=["first passage", "second passage"],
    )
    prompt = fake_groq.prompts[0]
    assert "What is karma?" in prompt
    assert "Karma is action." in prompt
    assert "first passage" in prompt and "second passage" in prompt


def test_relevancy_prompt_contains_question_and_answer_but_no_context(fake_groq):
    scorer.score_answer_relevancy("What is karma?", "Karma is action.")
    prompt = fake_groq.prompts[0]
    assert "What is karma?" in prompt
    assert "Karma is action." in prompt
    assert "CONTEXT" not in prompt


# ── Failure behaviour ────────────────────────────────────────────────────────

def test_unparseable_reply_scores_zero(fake_groq):
    fake_groq.reply = "I think it is quite faithful"
    assert scorer.score_faithfulness("q", "a", ["ctx"]) == 0.0


def test_api_failure_scores_zero(fake_groq):
    """
    Characterisation test: documents what the code does today.

    A Groq outage or rate limit comes back as 0.0, which is indistinguishable
    from "the answer is completely unfaithful". In the pipeline that means every
    query during an outage looks unfaithful and triggers ARR. Worth deciding
    whether scoring failures should be raised or reported as "unknown" instead.
    """
    fake_groq.error = RuntimeError("429 rate limited")
    assert scorer.score_faithfulness("q", "a", ["ctx"]) == 0.0
    assert scorer.score_answer_relevancy("q", "a") == 0.0


# ── Batch evaluation ─────────────────────────────────────────────────────────

def test_batch_evaluate_averages_the_scores(monkeypatch):
    scores = iter([
        {"faithfulness": 1.0, "answer_relevancy": 0.5, "context_recall": None},
        {"faithfulness": 0.5, "answer_relevancy": 1.0, "context_recall": None},
    ])
    monkeypatch.setattr(scorer, "score_all_metrics", lambda **kwargs: next(scores))

    result = scorer.batch_evaluate([
        {"id": "Q1", "question": "q1", "answer": "a1", "contexts": ["c1"]},
        {"id": "Q2", "question": "q2", "answer": "a2", "contexts": ["c2"]},
    ])

    assert result["n_samples"] == 2
    assert result["mean_faithfulness"] == pytest.approx(0.75)
    assert result["mean_answer_relevancy"] == pytest.approx(0.75)
    assert [r["id"] for r in result["raw"]] == ["Q1", "Q2"]


def test_batch_evaluate_of_nothing_reports_an_error():
    assert scorer.batch_evaluate([]) == {"error": "No results"}


# ── Prompts: the grounding contract ──────────────────────────────────────────

def test_system_prompt_tells_the_model_to_stay_grounded_and_to_refuse():
    assert "ONLY use information from the provided verses" in SYSTEM_PROMPT
    assert "CITE the verse reference" in SYSTEM_PROMPT
    # The live out-of-scope test looks for this refusal, so it must keep existing.
    assert "do not provide sufficient information" in SYSTEM_PROMPT


def test_user_prompt_contains_the_question_and_each_verse():
    verses = [
        make_verse(2, 47, "Right to action alone."),
        make_verse(3, 19, "Act without attachment."),
    ]
    prompt = build_user_prompt("What is duty?", verses)

    assert "QUESTION: What is duty?" in prompt
    assert "[BG 2:47]" in prompt and "Right to action alone." in prompt
    assert "[BG 3:19]" in prompt and "Act without attachment." in prompt
    assert prompt.index("[BG 2:47]") < prompt.index("[BG 3:19]")   # order is kept


def test_user_prompt_omits_empty_sanskrit_lines():
    verse = make_verse(2, 47, "Gloss only.", sanskrit_raw="", iast="")
    prompt = build_user_prompt("What is duty?", [verse])
    assert "Sanskrit:" not in prompt
    assert "IAST:" not in prompt
    assert "English: Gloss only." in prompt
