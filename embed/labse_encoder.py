"""
embed/labse_encoder.py
----------------------
LaBSE (Language-Agnostic BERT Sentence Embeddings) encoder wrapper.

LaBSE is chosen per SDS Section 6.2.2 for its multilingual capability
covering Sanskrit-adjacent scripts (Devanagari) and English in a shared
semantic space. Output dimensionality: 768.

Model: sentence-transformers/LaBSE
"""

import logging
import numpy as np
from functools import lru_cache
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

MODEL_NAME = "sentence-transformers/LaBSE"
_model = None


def get_model() -> SentenceTransformer:
    """Lazy-load LaBSE model (singleton)."""
    global _model
    if _model is None:
        logger.info(f"Loading LaBSE model: {MODEL_NAME} ...")
        _model = SentenceTransformer(MODEL_NAME)
        logger.info("LaBSE model loaded.")
    return _model


def encode(text: str | list[str], batch_size: int = 32) -> np.ndarray:
    """
    Encode text(s) into 768-dim LaBSE embeddings.

    Args:
        text: Single string or list of strings to encode.
        batch_size: Number of texts to encode per batch.

    Returns:
        numpy array of shape (N, 768) where N is number of texts.
        For a single string, returns shape (768,).
    """
    model = get_model()
    single = isinstance(text, str)
    texts = [text] if single else text

    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=len(texts) > 10,
        normalize_embeddings=True,  # L2 normalize for cosine similarity via dot product
        convert_to_numpy=True,
    )

    return embeddings[0] if single else embeddings


def encode_query(query: str) -> np.ndarray:
    """Encode a user query. Alias for encode() with single string."""
    return encode(query)


def encode_sanskrit_tokens(tokens: list[str]) -> np.ndarray:
    """
    Encode Sanskrit tokens as a single joined string.
    Tokens are joined with spaces for the encoder.

    Args:
        tokens: List of Sanskrit morpheme tokens from SNP module.

    Returns:
        768-dim embedding vector.
    """
    if not tokens:
        raise ValueError("Cannot encode empty token list")
    joined = " ".join(tokens)
    return encode(joined)


def encode_corpus_batch(
    records: list[dict],
    batch_size: int = 32
) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """
    Encode an entire corpus batch, producing both Sanskrit and English embeddings.

    Args:
        records: List of corpus records with 'sanskrit_tokens' and 'english_gloss' fields.
        batch_size: Encoding batch size.

    Returns:
        Tuple of (sk_embeddings, en_embeddings), each a list of np.ndarray.
    """
    sk_texts = [" ".join(r["sanskrit_tokens"]) for r in records]
    en_texts = [r["english_gloss"] for r in records]

    logger.info(f"Encoding {len(records)} Sanskrit token sequences...")
    sk_embeddings = encode(sk_texts, batch_size=batch_size)

    logger.info(f"Encoding {len(records)} English glosses...")
    en_embeddings = encode(en_texts, batch_size=batch_size)

    return list(sk_embeddings), list(en_embeddings)


if __name__ == "__main__":
    # Quick sanity check
    test_en = "Perform your duty without attachment to its fruits."
    test_sk = "कर्म करो फल की चिन्ता मत करो"

    vec_en = encode_query(test_en)
    vec_sk = encode_query(test_sk)
    print(f"English embedding shape: {vec_en.shape}")
    print(f"Sanskrit embedding shape: {vec_sk.shape}")

    # Cosine similarity (both normalized, so dot product = cosine)
    sim = float(np.dot(vec_en, vec_sk))
    print(f"Cross-lingual cosine similarity: {sim:.4f}")
