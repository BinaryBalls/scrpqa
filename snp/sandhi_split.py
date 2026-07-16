"""
snp/sandhi_split.py
-------------------
Sanskrit NLP Preprocessor — Stage 1: Sandhi Splitting.

Uses indic-nlp-library for Unicode normalization and tokenization.
Fully offline — no external API required.

SDS Reference: Module 1 (SNP), step 2.
"""

import logging
import re

logger = logging.getLogger(__name__)

try:
    from indicnlp.tokenize import indic_tokenize
    from indicnlp.normalize.indic_normalize import IndicNormalizerFactory
    INDIC_NLP_AVAILABLE = True
    _factory = IndicNormalizerFactory()
    _normalizer = _factory.get_normalizer('sa')
    logger.info("indic-nlp-library loaded successfully.")
except ImportError:
    INDIC_NLP_AVAILABLE = False
    logger.warning("indic-nlp-library not available. Using basic tokenization.")

LANG = "sa"

# Devanagari punctuation to strip
PUNCTUATION = {'।', '॥', '|', '||', '.', ',', '!', '?', ';', ':'}

# Common Sanskrit sandhi rules (external sandhi at word boundaries)
# Maps (ending, beginning) -> split forms
SANDHI_RULES = [
    # Visarga sandhi
    (r'ः\s+([कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह])', r'ः \1'),
    # A + A = AA
    (r'ा([अआ])', r'ा \1'),
    # Final a/aa + vowel
    (r'([अआ])([इईउऊएओ])', r'\1 \2'),
]


def normalize_devanagari(text: str) -> str:
    """Unicode normalization for Devanagari text."""
    if not text:
        return ""
    if INDIC_NLP_AVAILABLE:
        return _normalizer.normalize(text.strip())
    # Fallback: basic cleanup
    return text.strip()


def apply_sandhi_rules(text: str) -> str:
    """
    Apply basic sandhi splitting rules to help tokenizer
    identify word boundaries more accurately.
    """
    for pattern, replacement in SANDHI_RULES:
        text = re.sub(pattern, replacement, text)
    return text


def split_sandhi(text: str) -> list[str]:
    """
    Tokenize Sanskrit Devanagari text using indic-nlp-library.

    Args:
        text: Raw Sanskrit Devanagari text.

    Returns:
        List of normalized Sanskrit tokens.
    """
    if not text or not text.strip():
        return []

    # Step 1: Normalize Unicode
    normalized = normalize_devanagari(text)

    # Step 2: Apply basic sandhi splitting hints
    normalized = apply_sandhi_rules(normalized)

    # Step 3: Tokenize
    if INDIC_NLP_AVAILABLE:
        tokens = indic_tokenize.trivial_tokenize(normalized, LANG)
    else:
        tokens = re.split(r'[\s।॥]+', normalized)

    # Step 4: Filter punctuation and empty tokens
    cleaned = [
        t.strip() for t in tokens
        if t.strip() and t.strip() not in PUNCTUATION and len(t.strip()) > 1
    ]

    return cleaned


def process_verse(sanskrit_raw: str) -> list[str]:
    """
    Full sandhi-splitting pipeline for a single shloka.

    Args:
        sanskrit_raw: Raw Devanagari text of the shloka.

    Returns:
        List of Sanskrit tokens after normalization and tokenization.
    """
    return split_sandhi(sanskrit_raw)


if __name__ == "__main__":
    test_verses = [
        "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः",
        "योगक्षेमं वहाम्यहम्",
        "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    ]
    for verse in test_verses:
        tokens = process_verse(verse)
        print(f"Input:  {verse}")
        print(f"Tokens: {tokens}")
        print()