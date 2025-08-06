import os
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
import PyPDF2
from docx import Document as DocxDocument
import re
from datetime import datetime

from app.models.document import Document, DocumentType, DocumentStatus, DocumentChunk
from app.utils.logger import get_logger

logger = get_logger(__name__)

class DocumentProcessor:
    def __init__(self, upload_dir: str):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(exist_ok=True)
    
    def process_file(self, file_path: str, filename: str) -> Document:
        """Process uploaded file and extract text content."""
        try:
            file_size = os.path.getsize(file_path)
            file_extension = Path(filename).suffix.lower()
            
            # Determine document type
            if file_extension == '.pdf':
                doc_type = DocumentType.PDF
                content = self._extract_pdf_text(file_path)
            elif file_extension == '.docx':
                doc_type = DocumentType.DOCX
                content = self._extract_docx_text(file_path)
            elif file_extension == '.txt':
                doc_type = DocumentType.TXT
                content = self._extract_txt_text(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
            
            # Create document record
            document = Document(
                id=str(uuid.uuid4()),
                filename=Path(filename).stem + file_extension,
                original_filename=filename,
                file_type=doc_type,
                file_size=file_size,
                upload_date=datetime.utcnow(),
                status=DocumentStatus.COMPLETED,
                content=content,
                processed_at=datetime.utcnow()
            )
            
            logger.info(f"Successfully processed document: {filename}")
            return document
            
        except Exception as e:
            logger.error(f"Error processing document {filename}: {str(e)}")
            raise
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            raise
        return text
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = DocxDocument(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            raise
    
    def _extract_txt_text(self, file_path: str) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error extracting TXT text: {str(e)}")
            raise
    
    def chunk_document(self, document: Document, chunk_size: int = 1000) -> List[DocumentChunk]:
        """Split document content into chunks for processing."""
        if not document.content:
            return []
        
        chunks = []
        content = document.content
        
        # Split by sentences or paragraphs
        sentences = re.split(r'[.!?]+', content)
        
        current_chunk = ""
        chunk_index = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                # Create chunk
                chunk = DocumentChunk(
                    id=str(uuid.uuid4()),
                    document_id=document.id,
                    chunk_index=chunk_index,
                    content=current_chunk.strip(),
                    metadata={
                        "chunk_size": len(current_chunk),
                        "sentence_count": len(current_chunk.split('.'))
                    }
                )
                chunks.append(chunk)
                
                current_chunk = sentence
                chunk_index += 1
            else:
                current_chunk += " " + sentence
        
        # Add remaining content
        if current_chunk.strip():
            chunk = DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=document.id,
                chunk_index=chunk_index,
                content=current_chunk.strip(),
                metadata={
                    "chunk_size": len(current_chunk),
                    "sentence_count": len(current_chunk.split('.'))
                }
            )
            chunks.append(chunk)
        
        logger.info(f"Created {len(chunks)} chunks from document {document.filename}")
        return chunks
