"""Small helpers shared by the test files."""
import sys
import types


def make_verse(chapter: int, verse: int, gloss: str = "A sample gloss.", **overrides) -> dict:
    """A verse dict shaped like the ones the retrieval layer returns."""
    data = {
        "verse_id": f"BG_CH{chapter}_V{verse}",
        "chapter": chapter,
        "verse": verse,
        "sanskrit_raw": "कर्मण्येवाधिकारस्ते",
        "iast": "karmaṇy evādhikāras te",
        "english_gloss": gloss,
        "similarity_score": 0.8,
        "rerank_score": 5.0,
    }
    data.update(overrides)
    return data


def make_pipeline_result(**overrides) -> dict:
    """A result dict shaped like eval.adaptive_retrieval.run_pipeline returns."""
    result = {
        "query": "ignored",
        "answer": "Act without attachment to results (BG 2:47).",
        "cited_verses": ["BG_CH2_V47"],
        "retrieved_verses": [
            make_verse(2, 47, "You have a right to action alone, never to its fruits."),
            make_verse(3, 19, "Act without attachment and you reach the highest."),
        ],
        "faithfulness_score": 0.9,
        "arr_triggered": False,
        "arr_expanded_k": 0,
        "passes": 1,
        "prompt_tokens": 100,
        "completion_tokens": 40,
    }
    result.update(overrides)
    return result


def install_stub_module(monkeypatch, name: str, **attrs):
    """
    Put a fake module into sys.modules for the length of one test.
    Used to stand in for heavy modules (chromadb, sentence-transformers, groq)
    so the tests run without downloading models or calling an API.
    """
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    monkeypatch.setitem(sys.modules, name, module)
    return module
