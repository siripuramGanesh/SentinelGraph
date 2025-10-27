from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class Provenance(BaseModel):
    source: str
    url: str
    published_at: str
    fetch_time: str

class DocChunk(BaseModel):
    id: str
    text: str
    chunk_ix: int
    doc_id: str
    entities: List[str] = []
    labels: List[str] = []
    metadata: Dict = Field(default_factory=dict)
    provenance: Provenance
