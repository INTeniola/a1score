import logging
from typing import List, Dict, Any, Optional, Tuple
import asyncio
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.document_processor import DocumentProcessor
from app.services.embeddings import EmbeddingsService
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)

class RAGService:
    """Main RAG (Retrieval Augmented Generation) service that orchestrates document processing and retrieval."""
    
    def __init__(self, db: Session):
        """
        Initialize the RAG service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.document_processor = DocumentProcessor()
        self.embeddings_service = EmbeddingsService()
        self.vector_store = VectorStore(db, self.embeddings_service)
    
    async def process_document_for_rag(
        self, 
        document_id: int, 
        file_path: str, 
        file_type: str,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Process a document for RAG: extract text, chunk it, generate embeddings, and store vectors.
        
        Args:
            document_id: ID of the document
            file_path: Path to the document file
            file_type: Type of the document
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary with processing results
        """
        try:
            if progress_callback:
                progress_callback(0, "Starting document processing...")
            
            # Step 1: Process document and extract text
            if progress_callback:
                progress_callback(10, "Extracting text from document...")
            
            processing_result = await self.document_processor.process_document(file_path, file_type)
            text_content = processing_result["content"]
            metadata = processing_result["metadata"]
            
            if not text_content.strip():
                raise ValueError("No text content extracted from document")
            
            # Step 2: Chunk the text
            if progress_callback:
                progress_callback(30, "Chunking text content...")
            
            chunks = self.document_processor.chunk_text(text_content, metadata)
            chunk_statistics = self.document_processor.get_chunk_statistics(chunks)
            
            if not chunks:
                raise ValueError("No chunks created from document")
            
            # Step 3: Generate embeddings
            if progress_callback:
                progress_callback(50, "Generating embeddings...")
            
            chunk_texts = [chunk.page_content for chunk in chunks]
            embeddings = self.embeddings_service.generate_embeddings_batch(chunk_texts)
            
            # Step 4: Prepare chunk data for storage
            if progress_callback:
                progress_callback(70, "Preparing chunks for storage...")
            
            chunk_data = []
            for i, chunk in enumerate(chunks):
                chunk_data.append({
                    "content": chunk.page_content,
                    "metadata": chunk.metadata
                })
            
            # Step 5: Store chunks and embeddings
            if progress_callback:
                progress_callback(80, "Storing chunks and embeddings...")
            
            # Delete existing chunks for this document
            self.vector_store.delete_document_chunks(document_id)
            
            # Store new chunks
            stored_chunks = await self.vector_store.store_document_chunks(
                document_id, chunk_data, embeddings
            )
            
            if progress_callback:
                progress_callback(100, "Document processing completed!")
            
            return {
                "success": True,
                "document_id": document_id,
                "chunks_created": len(stored_chunks),
                "chunk_statistics": chunk_statistics,
                "processing_metadata": {
                    "word_count": processing_result["word_count"],
                    "char_count": processing_result["char_count"],
                    "extracted_metadata": metadata
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing document for RAG: {str(e)}")
            if progress_callback:
                progress_callback(-1, f"Error: {str(e)}")
            raise
    
    def search_documents(
        self, 
        query: str, 
        user_id: int,
        limit: int = 10, 
        similarity_threshold: float = 0.7,
        document_ids: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant document chunks using semantic search.
        
        Args:
            query: Search query
            user_id: ID of the user performing the search
            limit: Maximum number of results
            similarity_threshold: Minimum similarity score
            document_ids: Optional list of specific document IDs to search
            
        Returns:
            List of relevant chunks with metadata
        """
        try:
            # If no specific documents provided, get user's documents
            if document_ids is None:
                user_documents = self.db.query(Document).filter(
                    Document.user_id == user_id
                ).all()
                document_ids = [doc.id for doc in user_documents]
            
            if not document_ids:
                return []
            
            # Search using the vector store
            results = self.vector_store.search_by_text(
                query_text=query,
                limit=limit,
                similarity_threshold=similarity_threshold,
                document_ids=document_ids
            )
            
            # Filter results to ensure user can only see their own documents
            filtered_results = []
            for result in results:
                if result["user_id"] == user_id:
                    filtered_results.append(result)
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            raise
    
    def get_document_chunks(self, document_id: int, user_id: int) -> List[Dict[str, Any]]:
        """
        Get all chunks for a specific document.
        
        Args:
            document_id: ID of the document
            user_id: ID of the user requesting chunks
            
        Returns:
            List of chunks with metadata
        """
        try:
            # Verify user owns the document
            document = self.db.query(Document).filter(
                Document.id == document_id,
                Document.user_id == user_id
            ).first()
            
            if not document:
                raise ValueError("Document not found or access denied")
            
            # Get chunks
            chunks = self.vector_store.get_document_chunks(document_id)
            
            # Convert to dictionary format
            chunk_data = []
            for chunk in chunks:
                chunk_data.append({
                    "id": chunk.id,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.content,
                    "metadata": chunk.metadata,
                    "created_at": chunk.created_at
                })
            
            return chunk_data
            
        except Exception as e:
            logger.error(f"Error getting document chunks: {str(e)}")
            raise
    
    def delete_document_from_rag(self, document_id: int, user_id: int) -> bool:
        """
        Delete a document and all its chunks from the RAG system.
        
        Args:
            document_id: ID of the document
            user_id: ID of the user requesting deletion
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Verify user owns the document
            document = self.db.query(Document).filter(
                Document.id == document_id,
                Document.user_id == user_id
            ).first()
            
            if not document:
                return False
            
            # Delete chunks
            deleted_count = self.vector_store.delete_document_chunks(document_id)
            
            logger.info(f"Deleted {deleted_count} chunks for document {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document from RAG: {str(e)}")
            raise
    
    def get_rag_statistics(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get statistics about the RAG system.
        
        Args:
            user_id: Optional user ID to get user-specific statistics
            
        Returns:
            Dictionary with RAG statistics
        """
        try:
            # Get vector store statistics
            vector_stats = self.vector_store.get_vector_statistics()
            
            # Get user-specific statistics if requested
            user_stats = {}
            if user_id:
                user_documents = self.db.query(Document).filter(
                    Document.user_id == user_id
                ).all()
                
                user_document_ids = [doc.id for doc in user_documents]
                user_chunks = self.db.query(DocumentChunk).filter(
                    DocumentChunk.document_id.in_(user_document_ids)
                ).count()
                
                user_stats = {
                    "user_documents": len(user_documents),
                    "user_chunks": user_chunks,
                    "user_document_ids": user_document_ids
                }
            
            return {
                "vector_store": vector_stats,
                "user_specific": user_stats,
                "embeddings_model": self.embeddings_service.get_model_info()
            }
            
        except Exception as e:
            logger.error(f"Error getting RAG statistics: {str(e)}")
            return {}
    
    def reindex_document(self, document_id: int, user_id: int) -> Dict[str, Any]:
        """
        Reindex a document (reprocess and update embeddings).
        
        Args:
            document_id: ID of the document to reindex
            user_id: ID of the user requesting reindexing
            
        Returns:
            Dictionary with reindexing results
        """
        try:
            # Get document
            document = self.db.query(Document).filter(
                Document.id == document_id,
                Document.user_id == user_id
            ).first()
            
            if not document:
                raise ValueError("Document not found or access denied")
            
            if not document.file_path:
                raise ValueError("Document file path not available")
            
            # Reprocess the document
            result = asyncio.run(self.process_document_for_rag(
                document_id=document_id,
                file_path=document.file_path,
                file_type=document.file_type
            ))
            
            return {
                "success": True,
                "document_id": document_id,
                "reindexing_result": result
            }
            
        except Exception as e:
            logger.error(f"Error reindexing document: {str(e)}")
            raise
