import openai
import numpy as np
from typing import List, Dict, Any, Optional
import hashlib
import json

from app.models.document import DocumentChunk
from app.utils.logger import get_logger

logger = get_logger(__name__)

class EmbeddingService:
    def __init__(self, api_key: str, model: str = "text-embedding-ada-002"):
        openai.api_key = api_key
        self.model = model
        self.chunk_size = 1000
        self.overlap = 200
        
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a given text."""
        try:
            response = openai.Embedding.create(
                input=text,
                model=self.model
            )
            return response['data'][0]['embedding']
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    def generate_chunk_embeddings(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        """Generate embeddings for all document chunks."""
        embedded_chunks = []
        
        for chunk in chunks:
            try:
                embedding = self.generate_embedding(chunk.content)
                chunk.embedding = embedding
                embedded_chunks.append(chunk)
            except Exception as e:
                logger.error(f"Error generating embedding for chunk {chunk.id}: {str(e)}")
                continue
                
        return embedded_chunks
    
    def search_similar_chunks(self, query_embedding: List[float], chunks: List[DocumentChunk], 
                            top_k: int = 5) -> List[Dict[str, Any]]:
        """Find most similar chunks using cosine similarity."""
        if not chunks or not any(chunk.embedding for chunk in chunks):
            return []
        
        similarities = []
        
        for chunk in chunks:
            if chunk.embedding:
                similarity = self._cosine_similarity(query_embedding, chunk.embedding)
                similarities.append({
                    'chunk': chunk,
                    'similarity': similarity
                })
        
        # Sort by similarity descending
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        
        return similarities[:top_k]
    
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
    
    def create_search_index(self, chunks: List[DocumentChunk]) -> Dict[str, Any]:
        """Create a searchable index from chunks."""
        index = {
            'chunks': [],
            'embeddings': [],
            'metadata': {}
        }
        
        for chunk in chunks:
            if chunk.embedding:
                index['chunks'].append(chunk)
                index['embeddings'].append(chunk.embedding)
                
        return index
