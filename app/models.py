from typing import List, Optional
from pydantic import BaseModel

class AnalyzeRequest(BaseModel):
    text: str

class Metadata(BaseModel):
    title: Optional[str]
    topics: List[str]
    sentiment: str
    keywords: List[str]

class AnalyzeResponse(BaseModel):
    summary: str
    metadata: Metadata
