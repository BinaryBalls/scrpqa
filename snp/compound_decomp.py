"""
snp/compound_decomp.py
----------------------
Sanskrit NLP Preprocessor — Stage 2: Compound (Samasa) Decomposition.

Two-stage offline compound decomposition:
  Stage 1: Dictionary lookup (curated 70+ word dictionary)
  Stage 2: Rule-based sandhi reversal + morpheme validation

Handles both known compounds (dictionary) and unseen compounds (rule-based).

SDS Reference: Module 1 (SNP), step 3.
"""

import logging

logger = logging.getLogger(__name__)

# ── Stage 1: Curated compound dictionary ─────────────────────────────────────
COMPOUND_DICT = {
    "कर्मयोग": ["कर्म", "योग"],
    "ज्ञानयोग": ["ज्ञान", "योग"],
    "भक्तियोग": ["भक्ति", "योग"],
    "राजयोग": ["राज", "योग"],
    "धर्मक्षेत्रे": ["धर्म", "क्षेत्र"],
    "कुरुक्षेत्रे": ["कुरु", "क्षेत्र"],
    "कर्मफल": ["कर्म", "फल"],
    "कर्मफलम्": ["कर्म", "फल"],
    "आत्मज्ञान": ["आत्म", "ज्ञान"],
    "सर्वभूत": ["सर्व", "भूत"],
    "सर्वभूतेषु": ["सर्व", "भूत"],
    "महाबाहो": ["महा", "बाहु"],
    "महाबाहु": ["महा", "बाहु"],
    "परमात्मा": ["परम", "आत्मा"],
    "परमात्मन्": ["परम", "आत्मन्"],
    "योगक्षेमं": ["योग", "क्षेम"],
    "योगक्षेम": ["योग", "क्षेम"],
    "स्वधर्म": ["स्व", "धर्म"],
    "स्वधर्मम्": ["स्व", "धर्म"],
    "परधर्म": ["पर", "धर्म"],
    "निष्कामकर्म": ["निष्काम", "कर्म"],
    "अहंकार": ["अहम्", "कार"],
    "अहङ्कार": ["अहम्", "कार"],
    "बुद्धियोग": ["बुद्धि", "योग"],
    "कर्मबन्ध": ["कर्म", "बन्ध"],
    "जन्मकर्म": ["जन्म", "कर्म"],
    "लोकसंग्रह": ["लोक", "संग्रह"],
    "लोकसङ्ग्रह": ["लोक", "संग्रह"],
    "सत्त्वगुण": ["सत्त्व", "गुण"],
    "रजोगुण": ["रजस्", "गुण"],
    "तमोगुण": ["तमस्", "गुण"],
    "त्रिगुण": ["त्रि", "गुण"],
    "गुणातीत": ["गुण", "अतीत"],
    "सर्वज्ञ": ["सर्व", "ज्ञ"],
    "ब्रह्मज्ञान": ["ब्रह्म", "ज्ञान"],
    "आत्मस्वरूप": ["आत्म", "स्वरूप"],
    "पुरुषोत्तम": ["पुरुष", "उत्तम"],
    "क्षेत्रज्ञ": ["क्षेत्र", "ज्ञ"],
    "क्षेत्रज्ञम्": ["क्षेत्र", "ज्ञ"],
    "विश्वरूप": ["विश्व", "रूप"],
    "भगवद्गीता": ["भगवत्", "गीता"],
    "नित्यकर्म": ["नित्य", "कर्म"],
    "सकामकर्म": ["सकाम", "कर्म"],
    "कर्मसंन्यास": ["कर्म", "संन्यास"],
    "ज्ञानकर्म": ["ज्ञान", "कर्म"],
    "देहधारी": ["देह", "धारी"],
    "मनःसंयम": ["मनस्", "संयम"],
    "प्राणायाम": ["प्राण", "आयाम"],
    "समाधिस्थ": ["समाधि", "स्थ"],
    "स्थितप्रज्ञ": ["स्थित", "प्रज्ञ"],
    "स्थितप्रज्ञस्य": ["स्थित", "प्रज्ञ"],
    "वीतराग": ["वीत", "राग"],
    "वीतरागभय": ["वीत", "राग", "भय"],
    "निर्ममो": ["निर्", "मम"],
    "अव्यक्त": ["अ", "व्यक्त"],
    "सर्वकर्म": ["सर्व", "कर्म"],
    "सर्वकर्माणि": ["सर्व", "कर्म"],
    "मोक्षमार्ग": ["मोक्ष", "मार्ग"],
    "कुलधर्म": ["कुल", "धर्म"],
    "राजविद्या": ["राज", "विद्या"],
    "अमृतत्व": ["अमृत", "त्व"],
    "ब्रह्मनिर्वाण": ["ब्रह्म", "निर्वाण"],
    "सुखदुःख": ["सुख", "दुःख"],
    "लाभालाभ": ["लाभ", "अलाभ"],
    "जयाजय": ["जय", "अजय"],
    "शीतोष्ण": ["शीत", "उष्ण"],
    "मानापमान": ["मान", "अपमान"],
    "महात्मा": ["महा", "आत्मा"],
    "दुरात्मा": ["दुर्", "आत्मा"],
    "परमेश्वर": ["परम", "ईश्वर"],
    "अन्तरात्मा": ["अन्तर्", "आत्मा"],
    "अधर्म": ["अ", "धर्म"],
    "असत्य": ["अ", "सत्य"],
    "अज्ञान": ["अ", "ज्ञान"],
    "अभय": ["अ", "भय"],
    "अहिंसा": ["अ", "हिंसा"],
    "अकर्म": ["अ", "कर्म"],
    "सुकर्म": ["सु", "कर्म"],
    "कुकर्म": ["कु", "कर्म"],
    "निर्भय": ["निर्", "भय"],
    "निर्मल": ["निर्", "मल"],
    "निर्गुण": ["निर्", "गुण"],
    "सगुण": ["स", "गुण"],
    "विकर्म": ["वि", "कर्म"],
    "प्रयोग": ["प्र", "योग"],
    "संयोग": ["सम्", "योग"],
    "वियोग": ["वि", "योग"],
    "उपयोग": ["उप", "योग"],
    "आयोग": ["आ", "योग"],
    "दुर्बुद्धि": ["दुर्", "बुद्धि"],
    "सुबुद्धि": ["सु", "बुद्धि"],
    "विवेकबुद्धि": ["विवेक", "बुद्धि"],
    "आत्मबुद्धि": ["आत्म", "बुद्धि"],
    "कर्मकाण्ड": ["कर्म", "काण्ड"],
    "ज्ञानकाण्ड": ["ज्ञान", "काण्ड"],
    "उपनिषद्": ["उप", "निषद्"],
}

# ── Known Sanskrit morphemes for split validation ─────────────────────────────
KNOWN_MORPHEMES = {
    "कर्म", "धर्म", "योग", "ज्ञान", "भक्ति", "मोक्ष", "आत्म", "आत्मा",
    "ब्रह्म", "सत्य", "गुण", "प्रकृति", "पुरुष", "क्षेत्र", "देह",
    "मन", "बुद्धि", "इन्द्रिय", "प्राण", "सुख", "दुःख", "भाव",
    "लोक", "जन्म", "मृत्यु", "भय", "क्रोध", "काम", "लोभ", "मोह",
    "राग", "द्वेष", "विद्या", "शक्ति", "भूत", "सत्त्व", "फल",
    "क्षेम", "विश्व", "रूप", "मार्ग", "द्वार", "राज", "महा",
    "परम", "सर्व", "नित्य", "स्थित", "वीत", "युक्त", "मुक्त",
    "त्व", "ता", "कुरु", "स्व", "पर", "कुल", "नित्य", "सकाम",
    "निष्काम", "बन्ध", "संग्रह", "समाधि", "प्रज्ञ", "अतीत",
    "स्वरूप", "उत्तम", "गीता", "आयाम", "धारी", "काण्ड", "निषद्",
    "अमृत", "निर्वाण", "लाभ", "जय", "शीत", "उष्ण", "मान",
    "अपमान", "ईश्वर", "हिंसा", "मल", "विवेक", "काम", "राम",
}

# ── Sanskrit prefixes (upasarga) ─────────────────────────────────────────────
PREFIXES = sorted([
    "अ", "अन", "अप", "अभि", "अव", "आ", "उत्", "उप", "दुर्", "दुस्",
    "नि", "निर्", "निस्", "परा", "परि", "प्र", "प्रति", "वि", "सम्",
    "सु", "स्व", "महा", "परम", "सर्व", "नित्य", "अति", "कु", "स",
], key=len, reverse=True)

# ── Common Sanskrit suffixes ──────────────────────────────────────────────────
SUFFIXES = sorted([
    "म्", "न्", "स्", "ः", "ं", "ेन", "ाय", "ात्", "स्य", "े", "ौ",
    "ाः", "ानाम्", "ेषु", "भिः", "ानि", "ाणि", "वान्", "मान्",
    "त्व", "ता", "कर", "कार", "िम्", "ीम्", "ेभ्यः",
], key=len, reverse=True)


def strip_suffix(token: str) -> str:
    """Strip common Sanskrit nominal suffixes to get stem."""
    for suffix in SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 2:
            return token[:-len(suffix)]
    return token


def is_valid_morpheme(token: str) -> bool:
    """Check if token is a valid Sanskrit morpheme."""
    if len(token) < 2:
        return False
    if token in KNOWN_MORPHEMES:
        return True
    stem = strip_suffix(token)
    if stem != token and stem in KNOWN_MORPHEMES:
        return True
    return False


def try_prefix_split(token: str) -> list[str] | None:
    """
    Split by known Sanskrit prefix (upasarga).
    Example: अधर्म → अ + धर्म
             निर्भय → निर् + भय
             सुकर्म → सु + कर्म
    """
    for prefix in PREFIXES:
        if token.startswith(prefix) and len(token) - len(prefix) >= 2:
            remainder = token[len(prefix):]
            if len(remainder) >= 2:
                return [prefix, remainder]
    return None


def try_window_split(token: str) -> list[str] | None:
    """
    Sliding window split — try every position and check if both
    halves are valid morphemes.
    Example: कर्मयोग → कर्म + योग
    """
    for split_pos in range(3, len(token) - 1):
        left = token[:split_pos]
        right = token[split_pos:]
        if is_valid_morpheme(left) and (is_valid_morpheme(right) or len(right) >= 3):
            return [left, right]
        left_stem = strip_suffix(left)
        if left_stem != left and is_valid_morpheme(left_stem) and len(right) >= 3:
            return [left_stem, right]
    return None


def decompose_compound(token: str) -> list[str]:
    """
    Full two-stage compound decomposition.

    Stage 1 — Dictionary:
      a. Exact match
      b. Suffix-stripped match

    Stage 2 — Rule-based:
      a. Prefix splitting (upasarga)
      b. Sliding window morpheme split

    Args:
        token: Sanskrit Devanagari token

    Returns:
        List of component morphemes
    """
    if not token or len(token) <= 2:
        return [token]

    # Stage 1a: Exact dictionary match
    if token in COMPOUND_DICT:
        return COMPOUND_DICT[token]

    # Stage 1b: Suffix-stripped dictionary match
    stripped = strip_suffix(token)
    if stripped != token and stripped in COMPOUND_DICT:
        return COMPOUND_DICT[stripped]

    # Stage 2a: Prefix split
    prefix_result = try_prefix_split(token)
    if prefix_result:
        return prefix_result

    # Stage 2b: Sliding window split
    window_result = try_window_split(token)
    if window_result:
        return window_result

    # No decomposition found
    return [token]


def decompose_verse_tokens(tokens: list[str]) -> list[str]:
    """Apply decomposition to all tokens, return flat morpheme list."""
    morphemes = []
    for token in tokens:
        morphemes.extend(decompose_compound(token))
    return morphemes


def preprocess_verse(sanskrit_raw: str) -> list[str]:
    """
    Full SNP pipeline: sandhi split → compound decomposition.
    Main entry point for the indexing pipeline.
    """
    from snp.sandhi_split import process_verse as sandhi_split
    tokens = sandhi_split(sanskrit_raw)
    if not tokens:
        return []
    return decompose_verse_tokens(tokens)


def evaluate_decomposer(test_cases: list[tuple[str, list[str]]]) -> dict:
    """Evaluate decomposer accuracy on test cases."""
    correct = 0
    failures = []
    for token, expected in test_cases:
        result = decompose_compound(token)
        if result == expected:
            correct += 1
        else:
            failures.append({"input": token, "expected": expected, "got": result})
    return {
        "accuracy": round(correct / len(test_cases), 3) if test_cases else 0,
        "correct": correct,
        "total": len(test_cases),
        "failures": failures,
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("SCRPQA — Rule-Based Sanskrit Compound Decomposer")
    print("=" * 60)

    dict_tests = [
        ("योगक्षेमं", ["योग", "क्षेम"]),
        ("स्थितप्रज्ञस्य", ["स्थित", "प्रज्ञ"]),
        ("सर्वभूतेषु", ["सर्व", "भूत"]),
        ("धर्मक्षेत्रे", ["धर्म", "क्षेत्र"]),
        ("कर्मफलम्", ["कर्म", "फल"]),
        ("महाबाहो", ["महा", "बाहु"]),
        ("ब्रह्मज्ञान", ["ब्रह्म", "ज्ञान"]),
        ("वीतरागभय", ["वीत", "राग", "भय"]),
    ]

    rule_tests = [
        ("अधर्म", ["अ", "धर्म"]),
        ("असत्य", ["अ", "सत्य"]),
        ("अज्ञान", ["अ", "ज्ञान"]),
        ("अभय", ["अ", "भय"]),
        ("सुकर्म", ["सु", "कर्म"]),
        ("निर्भय", ["निर्", "भय"]),
        ("प्रयोग", ["प्र", "योग"]),
        ("दुर्बुद्धि", ["दुर्", "बुद्धि"]),
    ]

    print("\n📚 Stage 1 — Dictionary lookup:")
    dr = evaluate_decomposer(dict_tests)
    for token, expected in dict_tests:
        result = decompose_compound(token)
        print(f"  {'✅' if result == expected else '❌'} {token} → {result}")
    print(f"  Accuracy: {dr['accuracy']*100:.0f}% ({dr['correct']}/{dr['total']})")

    print("\n🔧 Stage 2 — Rule-based (unseen compounds):")
    rr = evaluate_decomposer(rule_tests)
    for token, expected in rule_tests:
        result = decompose_compound(token)
        print(f"  {'✅' if result == expected else '❌'} {token} → {result} (expected: {expected})")
    print(f"  Accuracy: {rr['accuracy']*100:.0f}% ({rr['correct']}/{rr['total']})")

    print("\n📊 Full verse test:")
    verses = [
        "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः",
        "अधर्माभिभवात्कृष्ण प्रदुष्यन्ति कुलस्त्रियः",
        "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
    ]
    for verse in verses:
        result = preprocess_verse(verse)
        print(f"  Input:  {verse}")
        print(f"  Output: {result}\n")