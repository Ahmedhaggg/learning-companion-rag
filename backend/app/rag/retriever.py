"""Vector search against Qdrant for Top-K chunk retrieval."""


async def retrieve_chunks(
    query: str,
    top_k: int = 5,
    filters: dict | None = None,
) -> list[dict]:
    """Retrieve the most relevant chunks for a given query.

    Args:
        query: The user query to search for.
        top_k: Number of top results to return.
        filters: Optional metadata filters to narrow the search.

    Returns:
        A list of chunk dicts ranked by relevance.
    """
    raise NotImplementedError
