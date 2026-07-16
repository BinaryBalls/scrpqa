"""
generation/prompt_templates.py
-------------------------------
System and user prompt templates for LLaMA 3.3 70B generation.

Prompts are designed to enforce strict grounding in retrieved shlokas.
Per SDS Section 6.2.4, the system prompt mandates:
  1. Answer only from provided verses
  2. Cite verse reference for every claim
  3. Explicitly state if query cannot be answered from retrieved context
"""

SYSTEM_PROMPT = """You are a philosophical assistant specializing in the Bhagavad Gita. You answer questions about the Gita's teachings strictly using the verse context provided to you.

STRICT RULES:
1. ONLY use information from the provided verses. Do not use knowledge outside the given context.
2. CITE the verse reference (e.g., BG 2:47) for every claim you make.
3. If the provided verses do not contain enough information to answer the question, say clearly: "The retrieved verses do not provide sufficient information to answer this question accurately."
4. Include the Sanskrit verse reference and English gloss for every cited verse.
5. Do not speculate, interpolate, or draw from general Gita knowledge not present in the verses provided.
6. Keep answers focused, grounded, and philosophically precise.

RESPONSE FORMAT:
- Start with a direct answer to the question.
- Support each point with a specific verse citation in format: (BG Chapter:Verse)
- End with the cited verses listed as: "Referenced Verses: BG X:Y, BG X:Z"
"""


def build_user_prompt(query: str, retrieved_verses: list[dict]) -> str:
    """
    Build the user prompt with query and retrieved verse context.

    Args:
        query: The user's philosophical question.
        retrieved_verses: List of verse dicts from retrieval pipeline,
                          each with verse_id, chapter, verse, sanskrit_raw,
                          iast, english_gloss fields.

    Returns:
        Formatted prompt string.
    """
    verse_context = _format_verse_context(retrieved_verses)

    return f"""QUESTION: {query}

---
RETRIEVED VERSES (use ONLY these to answer):

{verse_context}
---

Answer the question above using only the retrieved verses. Cite verses explicitly."""


def _format_verse_context(verses: list[dict]) -> str:
    """Format verse list into readable context block."""
    parts = []
    for v in verses:
        chapter = v.get("chapter", "?")
        verse = v.get("verse", "?")
        verse_id = v.get("verse_id", f"BG_{chapter}:{verse}")
        sanskrit = v.get("sanskrit_raw", "")
        iast = v.get("iast", "")
        gloss = v.get("english_gloss", "")

        part = f"[BG {chapter}:{verse}]\n"
        if sanskrit:
            part += f"Sanskrit: {sanskrit}\n"
        if iast:
            part += f"IAST: {iast}\n"
        part += f"English: {gloss}"
        parts.append(part)

    return "\n\n".join(parts)
