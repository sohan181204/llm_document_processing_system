import json
import os
from typing import List, Dict, Any, Optional
import numpy as np
from dataclasses import dataclass
from pathlib import Path

from app.models.document import DocumentChunk
from app.utils.logger import get_logger

logger = get_logger(__name__)

@dataclass
class SearchResult:
    chunk: DocumentChunk
    similarity: float
    metadata: Dict[str, Any]

class VectorStore:
    def __init__(self, storage_dir: str = "vector_store"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.embeddings_file = self.storage_dir / "embeddings.json"
        self.chunks_file = self.storage_dir / "chunks.json"
        
    def add_chunks(self, chunks: List[DocumentChunk]) -> None:
        """Add chunks with embeddings to the vector store."""
        # Load existing data
        existing_chunks = self._load_chunks()
        existing_embeddings = self._load_embeddings()
        
        # Add new chunks
        for chunk in chunks:
            if chunk.embedding:
                chunk_id = chunk.id
                existing_chunks[chunk_id] = {
                    'id': chunk.id,
                    'document_id': chunk.document_id,
                    'chunk_index': chunk.chunk_index,
                    'content': chunk.content,
                    'metadata': chunk.metadata
                }
                existing_embeddings[chunk_id] = chunk.embedding
        
        # Save updated data
        self._save_chunks(existing_chunks)
        self._save_embeddings(existing_embeddings)
        
    def search(self, query_embedding: List[float], top_k: int = 5, 
               document_id: Optional[str] = None) -> List[SearchResult]:
        """Search for similar chunks using cosine similarity."""
        chunks = self._load_chunks()
        embeddings = self._load_embeddings()
        
        if not embeddings:
            return []
        
        results = []
        
        for chunk_id, embedding in embeddings.items():
            if document_id and chunks[chunk_id]['document_id'] != document_id:
                continue
                
            similarity = self._cosine_similarity(query_embedding, embedding)
            if similarity > 0.0:
                chunk_data = chunks[chunk_id]
                chunk = DocumentChunk(
                    id=chunk_data['id'],
                    document_id=chunk_data['document_id'],
                    chunk_index=chunk_data['chunk_index'],
                    content=chunk_data['content'],
                    metadata=chunk_data['metadata']
                )
                results.append(SearchResult(
                    chunk=chunk,
                    similarity=similarity,
                    metadata={'chunk_id': chunk_id}
                ))
        
        # Sort by similarity descending
        results.sort(key=lambda x: x.similarity, reverse=True)
        return results[:top_k]
    
    def get_chunks_by_document(self, document_id: str) -> List[DocumentChunk]:
        """Get all chunks for a specific document."""
        chunks = self._load_chunks()
        embeddings = self._load_embeddings()
        
        document_chunks = []
        for chunk_id, chunk_data in chunks.items():
            if chunk_data['document_id'] == chunk_id and chunk_id in embeddings:
                chunk = DocumentChunk(
                    id=chunk_data['id'],
                    document_id=chunk_data['document_id'],
                    chunk_index=chunk_data['chunk_index'],
                    content=chunk_data['content'],
                    metadata=chunk_data['metadata']
                )
                document_chunks.append(chunk)
        
        return sorted(document_chunks, key=lambda x: x.chunk_index)
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        return float(dot_product / (norm1 * norm2))
    
    def _load_chunks(self) -> Dict[str, Dict[str, Any]]:
        """Load chunks from storage."""
        if not self.chunks_file.exists():
            return {}
        
        try:
            with open(self.chunks_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading chunks: {str(e)}")
            return {}
    
    def _save_chunks(self, chunks: Dict[str, Dict[str, Any]]) -> None:
        """Save chunks to storage."""
        try:
            with open(self.chunks_file, 'w') as f:
                json.dump(chunks, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving chunks: {str(e)}")
    
    def _load_embeddings(self) -> Dict[str, List[float]]:
        """Load embeddings from storage."""
        if not self.embeddings_file.exists():
            return {}
        
        try:
            with open(self.embeddings_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading embeddings: {str(e)}")
            return {}
    
    def _save_embeddings(self, embeddings: Dict[str, List[float]]) -> None:
        """Save embeddings to storage."""
        try:
            with open(self.embeddings_file, 'w') as f:
                json.dump(embeddings, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving embeddings: {str(e)}")
    
    def clear_store(self) -> None:
        """Clear all stored data."""
        if self.embeddings_file.exists():
            self.embeddings_file.unlink()
        if self.chunks_file.exists():
            self.chunks_file.unlink()
