import os
import io
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

# Document processing libraries
import PyPDF2
from docx import Document as DocxDocument
import aiofiles

# LangChain for text processing
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document as LangChainDocument

from app.models.document import FileType

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Service for processing various document types and extracting text content."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    async def process_document(self, file_path: str, file_type: FileType) -> Dict[str, Any]:
        """
        Process a document and extract text content.
        
        Args:
            file_path: Path to the document file
            file_type: Type of the document
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            if file_type == FileType.PDF:
                return await self._process_pdf(file_path)
            elif file_type == FileType.DOCX:
                return await self._process_docx(file_path)
            elif file_type == FileType.TXT:
                return await self._process_txt(file_path)
            elif file_type == FileType.MD:
                return await self._process_md(file_path)
            elif file_type == FileType.HTML:
                return await self._process_html(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
                
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            raise
    
    async def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process PDF documents."""
        try:
            text_content = ""
            metadata = {"pages": 0, "title": "", "author": ""}
            
            async with aiofiles.open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata["pages"] = len(pdf_reader.pages)
                
                # Extract metadata
                if pdf_reader.metadata:
                    metadata["title"] = pdf_reader.metadata.get("/Title", "")
                    metadata["author"] = pdf_reader.metadata.get("/Author", "")
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text_content += f"\n--- Page {page_num + 1} ---\n{page_text}"
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                        continue
            
            return {
                "content": text_content.strip(),
                "metadata": metadata,
                "word_count": len(text_content.split()),
                "char_count": len(text_content)
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            raise
    
    async def _process_docx(self, file_path: str) -> Dict[str, Any]:
        """Process DOCX documents."""
        try:
            doc = DocxDocument(file_path)
            
            # Extract text content
            text_content = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content += paragraph.text + "\n"
            
            # Extract metadata
            metadata = {
                "title": doc.core_properties.title or "",
                "author": doc.core_properties.author or "",
                "created": str(doc.core_properties.created) if doc.core_properties.created else "",
                "modified": str(doc.core_properties.modified) if doc.core_properties.modified else ""
            }
            
            return {
                "content": text_content.strip(),
                "metadata": metadata,
                "word_count": len(text_content.split()),
                "char_count": len(text_content)
            }
            
        except Exception as e:
            logger.error(f"Error processing DOCX {file_path}: {str(e)}")
            raise
    
    async def _process_txt(self, file_path: str) -> Dict[str, Any]:
        """Process plain text documents."""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
            
            return {
                "content": content.strip(),
                "metadata": {"encoding": "utf-8"},
                "word_count": len(content.split()),
                "char_count": len(content)
            }
            
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                async with aiofiles.open(file_path, 'r', encoding='latin-1') as file:
                    content = await file.read()
                
                return {
                    "content": content.strip(),
                    "metadata": {"encoding": "latin-1"},
                    "word_count": len(content.split()),
                    "char_count": len(content)
                }
            except Exception as e:
                logger.error(f"Error processing TXT {file_path} with fallback encoding: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"Error processing TXT {file_path}: {str(e)}")
            raise
    
    async def _process_md(self, file_path: str) -> Dict[str, Any]:
        """Process Markdown documents."""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
            
            # Extract metadata from frontmatter if present
            metadata = {}
            if content.startswith('---'):
                try:
                    parts = content.split('---', 2)
                    if len(parts) >= 3:
                        frontmatter = parts[1].strip()
                        content = parts[2].strip()
                        
                        # Simple frontmatter parsing
                        for line in frontmatter.split('\n'):
                            if ':' in line:
                                key, value = line.split(':', 1)
                                metadata[key.strip()] = value.strip()
                except Exception:
                    pass  # If frontmatter parsing fails, continue with full content
            
            return {
                "content": content.strip(),
                "metadata": metadata,
                "word_count": len(content.split()),
                "char_count": len(content)
            }
            
        except Exception as e:
            logger.error(f"Error processing MD {file_path}: {str(e)}")
            raise
    
    async def _process_html(self, file_path: str) -> Dict[str, Any]:
        """Process HTML documents."""
        try:
            from bs4 import BeautifulSoup
            
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                html_content = await file.read()
            
            # Parse HTML and extract text
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text_content = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text_content.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text_content = ' '.join(chunk for chunk in chunks if chunk)
            
            # Extract metadata
            metadata = {}
            if soup.title:
                metadata["title"] = soup.title.string
            if soup.find('meta', attrs={'name': 'description'}):
                metadata["description"] = soup.find('meta', attrs={'name': 'description'})['content']
            
            return {
                "content": text_content.strip(),
                "metadata": metadata,
                "word_count": len(text_content.split()),
                "char_count": len(text_content)
            }
            
        except Exception as e:
            logger.error(f"Error processing HTML {file_path}: {str(e)}")
            raise
    
    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[LangChainDocument]:
        """
        Split text into chunks using LangChain's text splitter.
        
        Args:
            text: Text content to chunk
            metadata: Additional metadata to include with chunks
            
        Returns:
            List of LangChain Document objects
        """
        try:
            if metadata is None:
                metadata = {}
            
            # Create a LangChain document
            doc = LangChainDocument(page_content=text, metadata=metadata)
            
            # Split the document
            chunks = self.text_splitter.split_documents([doc])
            
            # Add chunk-specific metadata
            for i, chunk in enumerate(chunks):
                chunk.metadata.update({
                    "chunk_index": i,
                    "chunk_size": len(chunk.page_content),
                    "word_count": len(chunk.page_content.split())
                })
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            raise
    
    def get_chunk_statistics(self, chunks: List[LangChainDocument]) -> Dict[str, Any]:
        """Get statistics about the chunks."""
        if not chunks:
            return {"total_chunks": 0, "avg_chunk_size": 0, "total_words": 0}
        
        total_chunks = len(chunks)
        total_words = sum(len(chunk.page_content.split()) for chunk in chunks)
        avg_chunk_size = total_words / total_chunks if total_chunks > 0 else 0
        
        return {
            "total_chunks": total_chunks,
            "avg_chunk_size": round(avg_chunk_size, 2),
            "total_words": total_words,
            "min_chunk_size": min(len(chunk.page_content.split()) for chunk in chunks),
            "max_chunk_size": max(len(chunk.page_content.split()) for chunk in chunks)
        }
