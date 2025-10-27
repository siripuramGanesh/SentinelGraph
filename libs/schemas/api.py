from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class AskRequest(BaseModel):
    query: str
    filters: Optional[Dict[str, Any]] = None
    mode: Optional[str] = Field(default="auto", description="'auto'|'graph'|'hybrid'")

class Citation(BaseModel):
    source: str
    url: Optional[str] = None
    snippet: Optional[str] = None

class AnswerResponse(BaseModel):
    answer: str
    citations: List[Citation] = []
    cost: float = 0.0
    latency_ms: int = 0
    trace_id: Optional[str] = None
