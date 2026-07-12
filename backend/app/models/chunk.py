from pydantic import BaseModel


class VectorChunk(BaseModel):
    id: str
    text: str
    chapter_id: int
    chapter_number: int
    chapter_title: str
    chunk_index: int
    vector: list[float] | None = None
