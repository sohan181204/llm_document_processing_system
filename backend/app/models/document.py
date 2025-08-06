from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class DocumentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    EMAIL = "email"

class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Document(BaseModel):
    id: Optional[str] = None
    filename: str
    original_filename: str
    file_type: DocumentType
    file_size: int
    upload_date: datetime
    status: DocumentStatus = DocumentStatus.PENDING
    content: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None

class DocumentChunk(BaseModel):
    id: Optional[str] = None
    document_id: str
    chunk_index: int
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    embedding: Optional[List[float]] = None

class QueryRequest(BaseModel):
    query: str
    document_ids: Optional[List[str]] = None
    max_results: int = 5
    include_context: bool = True

class QueryResponse(BaseModel):
    query: str
    decision: str
    amount: Optional[float] = None
    justification: str
    relevant_clauses: List[Dict[str, Any]]
    confidence: float
    processing_time: float
    document_references: List[str]
