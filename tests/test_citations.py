"""
Tests for how the generator decides which retrieved verses an answer cited
(generation/llm_generator.py -> _extract_cited_verses).

The two xfail tests describe real bugs found while writing this suite. They are
marked strict, so the day the bug is fixed they flip to "unexpectedly passed"
and tell you to remove the marker.
"""
import pytest

from generation.llm_generator import _extract_cited_verses as extract
from helpers import make_verse


def test_verse_cited_in_bg_format_is_found():
    verses = [make_verse(2, 47), make_verse(3, 19)]
    assert extract("Act without attachment (BG 2:47).", verses) == ["BG_CH2_V47"]


@pytest.mark.parametrize(
    "answer",
    [
        "See BG 2:47 for this.",
        "See BG2:47 for this.",
        "See 2:47 for this.",
        "See BG_CH2_V47 for this.",
    ],
)
def test_all_supported_citation_formats_are_recognised(answer):
    assert extract(answer, [make_verse(2, 47)]) == ["BG_CH2_V47"]


def test_verse_that_is_not_mentioned_is_not_cited():
    verses = [make_verse(2, 47), make_verse(3, 19)]
    assert extract("The soul is eternal (BG 2:20).", verses) == []


def test_several_citations_come_back_in_retrieval_order():
    verses = [make_verse(2, 47), make_verse(3, 19), make_verse(6, 5)]
    answer = "First BG 6:5, then BG 2:47."
    assert extract(answer, verses) == ["BG_CH2_V47", "BG_CH6_V5"]


def test_answer_with_no_citations_returns_an_empty_list():
    assert extract("The retrieved verses do not provide sufficient information.", [make_verse(2, 47)]) == []


@pytest.mark.xfail(
    strict=True,
    reason="Known bug: the bare marker '2:47' also matches inside 'BG 12:47', "
           "so a chapter 12 citation marks the chapter 2 verse as cited.",
)
def test_chapter_12_citation_is_not_mistaken_for_chapter_2():
    assert extract("Devotion is described in BG 12:47.", [make_verse(2, 47)]) == []


@pytest.mark.xfail(
    strict=True,
    reason="Known bug: 'BG 2:4' is a prefix of 'BG 2:47', so citing verse 47 "
           "also marks verse 4 as cited.",
)
def test_verse_47_citation_is_not_mistaken_for_verse_4():
    assert extract("Act without attachment (BG 2:47).", [make_verse(2, 4)]) == []
