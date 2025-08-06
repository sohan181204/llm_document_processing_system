from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import uuid

from app.models.document import Document, QueryRequest, QueryResponse
from app.services.document_processor import DocumentProcessor
from app.services.llm_service import LLMService
from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])

# Initialize services
document_processor = DocumentProcessor(settings.UPLOAD_DIR)
llm_service = LLMService(settings.OPENAI_API_KEY, settings.DEFAULT_MODEL)

@router.post("/upload", response_model=Document)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    """Upload and process a document file."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Validate file type
    allowed_extensions = {'.pdf', '.docx', '.txt'}
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}_{file.filename}")
    
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process document
        document = document_processor.process_file(file_path, file.filename)
        
        # Clean up temporary file
        os.remove(file_path)
        
        logger.info(f"Successfully uploaded and processed document: {file.filename}")
        return document
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(file_path):
            os.remove(file_path)
        logger.error(f"Error processing upload: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
):
    """Process a natural language query against uploaded documents."""
    try:
        # For now, we'll use a mock response since we need to integrate with actual document storage
        # In a real implementation, this would retrieve documents and process them
        
        # Mock response for demonstration
        response = QueryResponse(
            query=request.query,
            decision="approved",
            amount=5000.0,
            justification="Based on the policy document, knee surgery is covered under the current policy terms.",
            relevant_clauses=[
                {
                    "clause_text": "All medically necessary surgical procedures are covered under this policy",
                    "clause_location": "Section 3.2, Page 15",
                    "relevance": "This clause directly supports coverage for knee surgery"
                }
            ],
            confidence=0.85,
            processing_time=1.2,
            document_references=["policy_document_001"]
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@router.get("/", response_model=List[Document])
async def list_documents():
    """List all processed documents."""
    # Mock response - in real implementation, this would query database
    return []

@router.get("/{document_id}", response_model=Document)
async def get_document(document_id: str):
    """Get a specific document by ID."""
    # Mock response - in real implementation, this would query database
    raise HTTPException(status_code=404, detail="Document not found")

@router.post("/{document_id}/process")
async def process_document(document_id: str):
    """Reprocess a document."""
    # Mock response - in real implementation, this would reprocess document
    return {"message": "Document processing initiated"}

@router.get("/{document_id}/chunks")
async def get_document_chunks(document_id: str):
    """Get chunks for a specific document."""
    # Mock response - in real implementation, this would return chunks
    return []

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "LLM Document Processing System",
        "version": "1.0.0"
    }
