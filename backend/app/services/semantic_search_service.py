from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import time

from app.models.document import QueryRequest, QueryResponse, DocumentChunk
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

@dataclass
class SearchResult:
    chunk: DocumentChunk
    similarity: float
    context: str

class SemanticSearchService:
    def __init__(self, openai_api_key: str, embedding_model: str = "text-embedding-ada-002", 
                 llm_model: str = "gpt-4"):
        self.embedding_service = EmbeddingService(openai_api_key, embedding_model)
        self.vector_store = VectorStore()
        self.llm_service = LLMService(openai_api_key, llm_model)
        
    def process_document(self, document_id: str, chunks: List[DocumentChunk]) -> None:
        """Process document chunks and add to vector store."""
        try:
            # Generate embeddings for chunks
            embedded_chunks = self.embedding_service.generate_chunk_embeddings(chunks)
            
            # Add to vector store
            self.vector_store.add_chunks(embedded_chunks)
            
            logger.info(f"Processed {len(embedded_chunks)} chunks for document {document_id}")
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            raise
    
    def search_documents(self, query: str, document_ids: Optional[List[str]] = None, 
                        top_k: int = 5) -> List[SearchResult]:
        """Search for relevant document chunks based on semantic similarity."""
        try:
            start_time = time.time()
            
            # Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(query)
            
            # Search vector store
            search_results = []
            
            if document_ids:
                # Search specific documents
                for doc_id in document_ids:
                    results = self.vector_store.search(
                        query_embedding, 
                        top_k=top_k, 
                        document_id=doc_id
                    )
                    search_results.extend(results)
            else:
                # Search all documents
                results = self.vector_store.search(query_embedding, top_k=top_k)
                search_results.extend(results)
            
            # Convert to SearchResult objects
            semantic_results = []
            for result in search_results:
                # Get context (surrounding chunks for better understanding)
                context = self._get_context(result.chunk)
                
                semantic_results.append(SearchResult(
                    chunk=result.chunk,
                    similarity=result.similarity,
                    context=context
                ))
            
            processing_time = time.time() - start_time
            logger.info(f"Search completed in {processing_time:.2f}s, found {len(semantic_results)} results")
            
            return semantic_results
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            raise
    
    def process_query(self, query: str, document_ids: Optional[List[str]] = None) -> QueryResponse:
        """Process a natural language query using semantic search and LLM."""
        try:
            start_time = time.time()
            
            # Search for relevant chunks
            search_results = self.search_documents(query, document_ids, top_k=5)
            
            if not search_results:
                return QueryResponse(
                    query=query,
                    decision="no_relevant_documents",
                    justification="No relevant documents found for this query.",
                    relevant_clauses=[],
                    confidence=0.0,
                    processing_time=time.time() - start_time,
                    document_references=[]
                )
            
            # Build context from search results
            context = self._build_context_from_results(search_results)
            
            # Process with LLM
            llm_response = self.llm_service.process_query(query, context)
            
            # Update processing time
            llm_response.processing_time = time.time() - start_time
            
            return llm_response
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return QueryResponse(
                query=query,
                decision="error",
                justification=f"Error processing query: {str(e)}",
                relevant_clauses=[],
                confidence=0.0,
                processing_time=0.0,
                document_references=[]
            )
    
    def _get_context(self, chunk: DocumentChunk, context_size: int = 2) -> str:
        """Get surrounding context for a chunk."""
        # For now, return the chunk content
        # In a more advanced implementation, this would fetch surrounding chunks
        return chunk.content
    
    def _build_context_from_results(self, search_results: List[SearchResult]) -> str:
        """Build context string from search results."""
        context_parts = []
        
        for i, result in enumerate(search_results):
            context_parts.append(
                f"Relevant Section {i+1} (Similarity: {result.similarity:.3f}):\n"
                f"{result.chunk.content}\n"
                f"Document: {result.chunk.document_id}, Chunk: {result.chunk.chunk_index}\n"
            )
        
        return "\n".join(context_parts)
    
    def get_document_chunks(self, document_id: str) -> List[DocumentChunk]:
        """Get all chunks for a specific document."""
        return self.vector_store.get_chunks_by_document(document_id)
    
    def clear_index(self) -> None:
        """Clear the entire search index."""
        self.vector_store.clear_store()
        logger.info("Search index cleared")
