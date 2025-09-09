import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import text
from pgvector.sqlalchemy import Vector

from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.services.embeddings import EmbeddingsService

logger = logging.getLogger(__name__)

class VectorStore:
    """Service for storing and retrieving vector embeddings using PostgreSQL with pgvector."""
    
    def __init__(self, db: Session, embeddings_service: EmbeddingsService):
        """
        Initialize the vector store.
        
        Args:
            db: Database session
            embeddings_service: Embeddings service instance
        """
        self.db = db
        self.embeddings_service = embeddings_service
    
    async def store_document_chunks(
        self, 
        document_id: int, 
        chunks: List[Dict[str, Any]], 
        embeddings: List[List[float]]
    ) -> List[DocumentChunk]:
        """
        Store document chunks with their embeddings.
        
        Args:
            document_id: ID of the document
            chunks: List of chunk data
            embeddings: List of embeddings for each chunk
            
        Returns:
            List of created DocumentChunk objects
        """
        try:
            if len(chunks) != len(embeddings):
                raise ValueError("Number of chunks must match number of embeddings")
            
            created_chunks = []
            
            for i, (chunk_data, embedding) in enumerate(zip(chunks, embeddings)):
                # Create DocumentChunk object
                chunk = DocumentChunk(
                    document_id=document_id,
                    chunk_index=i,
                    content=chunk_data["content"],
                    embedding=embedding,
                    metadata=chunk_data.get("metadata", {})
                )
                
                self.db.add(chunk)
                created_chunks.append(chunk)
            
            self.db.commit()
            
            # Refresh all chunks to get their IDs
            for chunk in created_chunks:
                self.db.refresh(chunk)
            
            logger.info(f"Stored {len(created_chunks)} chunks for document {document_id}")
            return created_chunks
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error storing document chunks: {str(e)}")
            raise
    
    def search_similar_chunks(
        self, 
        query_embedding: List[float], 
        limit: int = 10, 
        similarity_threshold: float = 0.7,
        document_ids: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar chunks using vector similarity.
        
        Args:
            query_embedding: Query embedding vector
            limit: Maximum number of results
            similarity_threshold: Minimum similarity score
            document_ids: Optional list of document IDs to search within
            
        Returns:
            List of similar chunks with metadata
        """
        try:
            # Convert embedding to numpy array for pgvector
            embedding_vector = np.array(query_embedding)
            
            # Build the query
            query = text("""
                SELECT 
                    dc.id,
                    dc.document_id,
                    dc.chunk_index,
                    dc.content,
                    dc.metadata,
                    dc.created_at,
                    d.title as document_title,
                    d.file_type,
                    d.user_id,
                    1 - (dc.embedding <=> :query_embedding) as similarity
                FROM document_chunks dc
                JOIN documents d ON dc.document_id = d.id
                WHERE 1 - (dc.embedding <=> :query_embedding) > :similarity_threshold
            """)
            
            # Add document filter if specified
            if document_ids:
                query = text(str(query) + " AND dc.document_id = ANY(:document_ids)")
                result = self.db.execute(
                    query,
                    {
                        "query_embedding": embedding_vector,
                        "similarity_threshold": similarity_threshold,
                        "document_ids": document_ids
                    }
                )
            else:
                result = self.db.execute(
                    query,
                    {
                        "query_embedding": embedding_vector,
                        "similarity_threshold": similarity_threshold
                    }
                )
            
            # Process results
            similar_chunks = []
            for row in result:
                similar_chunks.append({
                    "id": row.id,
                    "document_id": row.document_id,
                    "chunk_index": row.chunk_index,
                    "content": row.content,
                    "metadata": row.metadata,
                    "created_at": row.created_at,
                    "document_title": row.document_title,
                    "file_type": row.file_type,
                    "user_id": row.user_id,
                    "similarity": float(row.similarity)
                })
            
            # Sort by similarity and limit results
            similar_chunks.sort(key=lambda x: x["similarity"], reverse=True)
            return similar_chunks[:limit]
            
        except Exception as e:
            logger.error(f"Error searching similar chunks: {str(e)}")
            raise
    
    def get_document_chunks(self, document_id: int) -> List[DocumentChunk]:
        """
        Get all chunks for a specific document.
        
        Args:
            document_id: ID of the document
            
        Returns:
            List of DocumentChunk objects
        """
        try:
            chunks = self.db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).order_by(DocumentChunk.chunk_index).all()
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error getting document chunks: {str(e)}")
            raise
    
    def delete_document_chunks(self, document_id: int) -> int:
        """
        Delete all chunks for a specific document.
        
        Args:
            document_id: ID of the document
            
        Returns:
            Number of deleted chunks
        """
        try:
            deleted_count = self.db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).delete()
            
            self.db.commit()
            logger.info(f"Deleted {deleted_count} chunks for document {document_id}")
            return deleted_count
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting document chunks: {str(e)}")
            raise
    
    def get_chunk_by_id(self, chunk_id: int) -> Optional[DocumentChunk]:
        """
        Get a specific chunk by ID.
        
        Args:
            chunk_id: ID of the chunk
            
        Returns:
            DocumentChunk object or None
        """
        try:
            return self.db.query(DocumentChunk).filter(
                DocumentChunk.id == chunk_id
            ).first()
            
        except Exception as e:
            logger.error(f"Error getting chunk by ID: {str(e)}")
            raise
    
    def update_chunk_embedding(self, chunk_id: int, new_embedding: List[float]) -> bool:
        """
        Update the embedding for a specific chunk.
        
        Args:
            chunk_id: ID of the chunk
            new_embedding: New embedding vector
            
        Returns:
            True if successful, False otherwise
        """
        try:
            chunk = self.db.query(DocumentChunk).filter(
                DocumentChunk.id == chunk_id
            ).first()
            
            if not chunk:
                return False
            
            chunk.embedding = new_embedding
            self.db.commit()
            
            logger.info(f"Updated embedding for chunk {chunk_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating chunk embedding: {str(e)}")
            raise
    
    def get_vector_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the vector store.
        
        Returns:
            Dictionary with vector store statistics
        """
        try:
            # Get total chunks count
            total_chunks = self.db.query(DocumentChunk).count()
            
            # Get total documents with chunks
            documents_with_chunks = self.db.query(DocumentChunk.document_id).distinct().count()
            
            # Get average chunks per document
            avg_chunks_per_doc = total_chunks / documents_with_chunks if documents_with_chunks > 0 else 0
            
            # Get embedding dimension (from first chunk)
            first_chunk = self.db.query(DocumentChunk).first()
            embedding_dim = len(first_chunk.embedding) if first_chunk else 0
            
            return {
                "total_chunks": total_chunks,
                "documents_with_chunks": documents_with_chunks,
                "average_chunks_per_document": round(avg_chunks_per_doc, 2),
                "embedding_dimension": embedding_dim,
                "model_info": self.embeddings_service.get_model_info()
            }
            
        except Exception as e:
            logger.error(f"Error getting vector statistics: {str(e)}")
            return {}
    
    def search_by_text(
        self, 
        query_text: str, 
        limit: int = 10, 
        similarity_threshold: float = 0.7,
        document_ids: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar chunks using text query.
        
        Args:
            query_text: Text query
            limit: Maximum number of results
            similarity_threshold: Minimum similarity score
            document_ids: Optional list of document IDs to search within
            
        Returns:
            List of similar chunks with metadata
        """
        try:
            # Generate embedding for the query text
            query_embedding = self.embeddings_service.generate_embedding(query_text)
            
            # Search using the embedding
            return self.search_similar_chunks(
                query_embedding=query_embedding,
                limit=limit,
                similarity_threshold=similarity_threshold,
                document_ids=document_ids
            )
            
        except Exception as e:
            logger.error(f"Error searching by text: {str(e)}")
            raise
