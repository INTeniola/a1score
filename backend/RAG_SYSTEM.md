# RAG (Retrieval Augmented Generation) System

## Overview

The A1Score RAG system enables intelligent document processing, semantic search, and content retrieval for the AI study tool. It processes uploaded documents, creates vector embeddings, and provides semantic search capabilities.

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Document      │    │   Text Chunking  │    │   Embeddings    │
│   Processing    │───▶│   (LangChain)    │───▶│   Generation    │
│   (PDF/DOCX/TXT)│    │                  │    │   (Transformers)│
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Semantic      │◀───│   Vector Store   │◀───│   Vector        │
│   Search        │    │   (PostgreSQL    │    │   Storage       │
│   Results       │    │   + pgvector)    │    │   (pgvector)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Components

### 1. Document Processing Service (`DocumentProcessor`)

**Features:**
- Supports multiple file formats: PDF, DOCX, TXT, MD, HTML
- Intelligent text extraction with metadata preservation
- Error handling for corrupted or unsupported files
- Text cleaning and preprocessing

**Supported Formats:**
- **PDF**: Uses PyPDF2 for text extraction, preserves page structure
- **DOCX**: Extracts text and metadata from Word documents
- **TXT**: Plain text with encoding detection
- **MD**: Markdown with frontmatter parsing
- **HTML**: HTML parsing with BeautifulSoup

### 2. Text Chunking (`LangChain`)

**Features:**
- Recursive character text splitting
- Configurable chunk size (default: 1000 characters)
- Overlap between chunks (default: 200 characters)
- Metadata preservation for each chunk
- Intelligent splitting on natural boundaries

**Configuration:**
```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    length_function=len,
    separators=["\n\n", "\n", " ", ""]
)
```

### 3. Embeddings Service (`EmbeddingsService`)

**Features:**
- Uses sentence-transformers library
- Default model: `all-MiniLM-L6-v2` (384 dimensions)
- Batch processing for efficiency
- Cosine similarity computation
- GPU acceleration support

**Model Information:**
- **Model**: all-MiniLM-L6-v2
- **Dimensions**: 384
- **Max Sequence Length**: 256 tokens
- **Performance**: Fast, good quality embeddings

### 4. Vector Storage (`VectorStore`)

**Features:**
- PostgreSQL with pgvector extension
- Efficient vector similarity search
- Indexed storage for fast retrieval
- User-based access control
- Metadata preservation

**Database Schema:**
```sql
CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id),
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(384) NOT NULL,
    metadata TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Vector similarity index
CREATE INDEX ON document_chunks USING ivfflat (embedding vector_cosine_ops);
```

### 5. RAG Service (`RAGService`)

**Features:**
- Orchestrates the entire RAG pipeline
- Background processing with progress tracking
- Error handling and recovery
- User-based document access control
- Statistics and monitoring

## API Endpoints

### Document Upload and Processing

#### `POST /api/rag/upload-and-process`
Upload a document and start background processing.

**Request:**
- `file`: Multipart file upload (PDF, DOCX, TXT, MD, HTML)

**Response:**
```json
{
  "message": "Document uploaded successfully",
  "document_id": 123,
  "filename": "document.pdf",
  "file_type": "pdf",
  "file_size": 1024000,
  "status": "processing"
}
```

#### `GET /api/rag/processing-status/{document_id}`
Get the processing status of a document.

**Response:**
```json
{
  "document_id": 123,
  "status": "processing",
  "progress": 75,
  "message": "Generating embeddings...",
  "result": null
}
```

### Semantic Search

#### `POST /api/rag/search`
Search for relevant document chunks using semantic search.

**Request:**
```json
{
  "query": "machine learning algorithms",
  "limit": 10,
  "similarity_threshold": 0.7,
  "document_ids": [1, 2, 3]
}
```

**Response:**
```json
[
  {
    "id": 456,
    "document_id": 123,
    "chunk_index": 5,
    "content": "Machine learning algorithms are...",
    "metadata": {"page": 3, "section": "Introduction"},
    "document_title": "ML Guide",
    "file_type": "pdf",
    "similarity": 0.85
  }
]
```

### Document Management

#### `GET /api/rag/documents/{document_id}/chunks`
Get all chunks for a specific document.

#### `DELETE /api/rag/documents/{document_id}`
Delete a document and all its chunks from the RAG system.

#### `POST /api/rag/documents/{document_id}/reindex`
Reindex a document (reprocess and update embeddings).

### System Monitoring

#### `GET /api/rag/stats`
Get RAG system statistics.

**Response:**
```json
{
  "vector_store": {
    "total_chunks": 1500,
    "documents_with_chunks": 25,
    "average_chunks_per_document": 60.0,
    "embedding_dimension": 384
  },
  "user_specific": {
    "user_documents": 5,
    "user_chunks": 300
  },
  "embeddings_model": {
    "model_name": "all-MiniLM-L6-v2",
    "embedding_dimension": 384,
    "max_sequence_length": 256,
    "device": "cpu"
  }
}
```

#### `GET /api/rag/health`
Health check for the RAG system.

## Usage Examples

### 1. Upload and Process a Document

```python
import requests

# Upload a PDF document
with open('study_guide.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/rag/upload-and-process',
        files={'file': f},
        headers={'Authorization': 'Bearer your_jwt_token'}
    )

document_id = response.json()['document_id']

# Check processing status
status_response = requests.get(
    f'http://localhost:8000/api/rag/processing-status/{document_id}',
    headers={'Authorization': 'Bearer your_jwt_token'}
)

print(status_response.json())
```

### 2. Search for Relevant Content

```python
search_request = {
    "query": "neural networks and deep learning",
    "limit": 5,
    "similarity_threshold": 0.7
}

response = requests.post(
    'http://localhost:8000/api/rag/search',
    json=search_request,
    headers={'Authorization': 'Bearer your_jwt_token'}
)

results = response.json()
for result in results:
    print(f"Similarity: {result['similarity']:.2f}")
    print(f"Content: {result['content'][:200]}...")
    print("---")
```

### 3. Get Document Chunks

```python
response = requests.get(
    'http://localhost:8000/api/rag/documents/123/chunks',
    headers={'Authorization': 'Bearer your_jwt_token'}
)

chunks = response.json()['chunks']
print(f"Document has {len(chunks)} chunks")
```

## Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/a1score

# Embeddings Model
EMBEDDINGS_MODEL=all-MiniLM-L6-v2

# Chunking Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Search Configuration
DEFAULT_SIMILARITY_THRESHOLD=0.7
MAX_SEARCH_RESULTS=50
```

### Model Configuration

You can change the embeddings model by modifying the `EmbeddingsService` initialization:

```python
# For better quality (slower)
embeddings_service = EmbeddingsService("all-mpnet-base-v2")

# For faster processing (lower quality)
embeddings_service = EmbeddingsService("all-MiniLM-L6-v2")
```

## Performance Considerations

### 1. Chunk Size Optimization
- **Small chunks (500-800 chars)**: Better precision, more chunks
- **Large chunks (1000-1500 chars)**: Better context, fewer chunks
- **Overlap**: 10-20% of chunk size for context preservation

### 2. Embedding Model Selection
- **all-MiniLM-L6-v2**: Fast, good quality, 384 dimensions
- **all-mpnet-base-v2**: Better quality, slower, 768 dimensions
- **all-distilroberta-v1**: Balanced option, 768 dimensions

### 3. Database Optimization
- Use pgvector indexes for fast similarity search
- Consider partitioning for large datasets
- Regular VACUUM and ANALYZE for performance

### 4. Batch Processing
- Process documents in background tasks
- Use batch embedding generation for efficiency
- Implement progress tracking for long operations

## Error Handling

The RAG system includes comprehensive error handling:

1. **File Processing Errors**: Graceful handling of corrupted files
2. **Embedding Generation Errors**: Retry mechanisms and fallbacks
3. **Database Errors**: Transaction rollback and recovery
4. **Memory Management**: Efficient processing of large documents

## Monitoring and Logging

- **Processing Progress**: Real-time status updates
- **Error Logging**: Detailed error messages and stack traces
- **Performance Metrics**: Processing times and resource usage
- **Usage Statistics**: Search patterns and document access

## Security Considerations

1. **User Isolation**: Users can only access their own documents
2. **File Validation**: Strict file type and size validation
3. **Input Sanitization**: Clean and validate all text inputs
4. **Access Control**: JWT-based authentication for all endpoints

## Future Enhancements

1. **Multi-language Support**: Support for non-English documents
2. **Advanced Chunking**: Semantic chunking based on content structure
3. **Hybrid Search**: Combine semantic and keyword search
4. **Caching**: Redis-based caching for frequent queries
5. **Real-time Updates**: WebSocket-based progress updates
6. **Document Versioning**: Support for document updates and versioning
