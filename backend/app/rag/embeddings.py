"""BGE-M3 embedding generation for text chunks."""


def get_embedding(text: str) -> list[float]:
    """Generate an embedding vector for a single text string.

    Args:
        text: The input text to embed.

    Returns:
        A list of floats representing the embedding vector.
    """
    raise NotImplementedError


def get_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """Generate embedding vectors for a batch of text strings.

    Args:
        texts: A list of input texts to embed.

    Returns:
        A list of embedding vectors, one per input text.
    """
    raise NotImplementedError
