"""
api/routes/recommendations.py
------------------------------
Personalized shloka recommendations based on query history.

Uses the existing ChromaDB retrieval to find related verses
based on the user's recent query topics.

Route:
  POST /recommendations — get 3 recommended shlokas
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class RecommendationRequest(BaseModel):
    recent_queries: list[str]  # last 3-5 queries from the user
    top_k: int = 3


class RecommendedVerse(BaseModel):
    verse_id: str
    chapter: int
    verse: int
    sanskrit_raw: str
    english_gloss: str
    similarity_score: float
    reason: str  # why this was recommended


@router.post("/recommendations", response_model=list[RecommendedVerse])
def get_recommendations(request: RecommendationRequest):
    """
    Get personalized shloka recommendations based on recent queries.

    Combines the user's recent queries into a single semantic search
    to find verses they haven't explicitly asked about but are related
    to their interests.
    """
    from retrieval.biencoder import retrieve

    if not request.recent_queries:
        return []

    # Combine recent queries into one semantic search string
    # Weight recent queries more by repeating them
    combined = " ".join(request.recent_queries[-3:])

    # Get more candidates than needed so we can diversify
    candidates = retrieve(combined, top_k=request.top_k * 3)

    # Build reason strings based on query overlap
    recommendations = []
    seen_chapters = set()

    for candidate in candidates:
        ch = candidate["chapter"]

        # Diversify across chapters
        if ch in seen_chapters:
            continue
        seen_chapters.add(ch)

        # Find which query this relates to most
        reason = _build_reason(candidate, request.recent_queries)

        recommendations.append(RecommendedVerse(
            verse_id=candidate["verse_id"],
            chapter=ch,
            verse=candidate["verse"],
            sanskrit_raw=candidate.get("sanskrit_raw", ""),
            english_gloss=candidate.get("english_gloss", ""),
            similarity_score=round(candidate["similarity_score"], 3),
            reason=reason,
        ))

        if len(recommendations) >= request.top_k:
            break

    return recommendations


def _build_reason(verse: dict, queries: list[str]) -> str:
    """Generate a human-readable reason for the recommendation."""
    gloss = verse.get("english_gloss", "").lower()
    ch = verse["chapter"]

    CHAPTER_THEMES = {
        1: "Arjuna's moral dilemma", 2: "the nature of the self and duty",
        3: "karma and selfless action", 4: "divine knowledge and sacrifice",
        5: "renunciation and inner peace", 6: "meditation and self-control",
        7: "knowledge of the Divine", 8: "the path at the time of death",
        9: "royal knowledge and devotion", 10: "divine manifestations",
        11: "the universal cosmic form", 12: "the yoga of devotion",
        13: "the field and its knower", 14: "the three modes of nature",
        15: "the supreme person", 16: "divine and demonic qualities",
        17: "faith and its threefold nature", 18: "liberation through renunciation",
    }

    theme = CHAPTER_THEMES.get(ch, f"Chapter {ch}")

    # Check for keyword overlap with queries
    keywords = ["duty", "karma", "soul", "mind", "knowledge", "devotion",
                "action", "peace", "yoga", "dharma", "self", "god", "nature"]

    for q in reversed(queries):  # most recent first
        q_lower = q.lower()
        for kw in keywords:
            if kw in q_lower and kw in gloss:
                return f"Related to your interest in {kw} — explores {theme}"

    return f"Expands on {theme}, related to your recent queries"