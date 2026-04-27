# Developer Guide - AI Chat System

A comprehensive guide for developers looking to extend, customize, or integrate the AI Chat System into their projects.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Component Breakdown](#component-breakdown)
3. [Extending the System](#extending-the-system)
4. [Integration Examples](#integration-examples)
5. [Performance Optimization](#performance-optimization)
6. [Troubleshooting Guide](#troubleshooting-guide)

## Architecture Overview

The system follows a modular, layered architecture:

```
┌─────────────────────────────────────┐
│   Application Layer                 │
│  (example_chat.py - CLI Interface)  │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   Chat System Layer                 │
│  (chat_system.py - Core Logic)      │
├──────────────┬──────────────────────┤
│  OpenAI API  │  History Management  │
│  Interface   │  & Efficiency Track  │
└──────────────┼──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   RAG Engine Layer                  │
│  (rag_engine.py - Document Proc.)   │
├──────────────┬──────────────────────┤
│  Doc Loading │  Chunking & Retrieval│
│  & Parsing   │  Similarity Matching │
└──────────────┼──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   Utility Layer                     │
│  (utils.py - Helper Functions)      │
├──────────────┬──────────────────────┤
│  File I/O    │  Text Processing     │
│  Tokenization│  Format Conversion   │
└─────────────────────────────────────┘
```

## Component Breakdown

### ChatSystem Class

**Purpose**: Central orchestrator for chat functionality

**Key Methods**:
```python
def __init__(api_key, system_message)
    # Initialize with API key and system prompt

def send_message(user_input, use_rag)
    # Send message and get response with full metadata

def add_document(file_path)
    # Add document to RAG pipeline

def get_conversation_summary()
    # Get session and conversation statistics

def export_conversation(file_path)
    # Save conversation to JSON

def load_conversation(file_path)
    # Load previously saved conversation

def get_efficiency_report()
    # Get performance and token metrics
```

**State Management**:
- `messages`: Active conversation messages (sent to API)
- `conversation_history`: Full history with metadata
- `rag`: RAGEngine instance for document processing
- Efficiency metrics: tracking API calls, tokens, cache hits

### RAGEngine Class

**Purpose**: Handles document loading, chunking, and relevance retrieval

**Key Methods**:
```python
def add_document(file_path)
    # Load and process document
    
def retrieve_relevant_chunks(query, top_k)
    # Get most relevant document sections
    
def augment_prompt_with_context(query, max_tokens)
    # Enhance query with document context
    
def get_status()
    # Return document and chunking statistics
    
def clear_documents()
    # Reset all loaded documents
```

**Storage**:
- `documents`: Dict mapping filename to list of chunks
- `chunk_metadata`: List of metadata for each chunk
- `total_doc_tokens`: Sum of all document tokens

### Utility Functions

Key utilities organized by purpose:

**Document Handling**:
- `load_document(file_path)`: Load from various formats
- `is_file_valid(file_path, max_size)`: Validate before loading
- `chunk_document(text, size, overlap)`: Split into overlapping chunks

**Text Processing**:
- `calculate_similarity(text1, text2)`: Word overlap similarity
- `estimate_tokens(text)`: Predict token count
- `clean_text(text)`: Normalize and sanitize

## Extending the System

### Adding Custom Document Formats

**Example: Add YAML support**

```python
# In utils.py, extend load_document():

def load_document(file_path: str) -> str:
    # ... existing code ...
    
    elif path.suffix == '.yaml':
        import yaml
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            return yaml.dump(data, default_flow_style=False)
    
    # ... rest of function ...
```

### Custom Similarity Metrics

**Example: Use TF-IDF instead of word overlap**

```python
# In rag_engine.py, add import:
from sklearn.feature_extraction.text import TfidfVectorizer

# Create custom RAGEngine subclass:
class AdvancedRAGEngine(RAGEngine):
    def __init__(self):
        super().__init__()
        self.vectorizer = TfidfVectorizer()
        self.tfidf_matrix = None
    
    def retrieve_relevant_chunks(self, query, top_k=5):
        if not self.documents:
            return []
        
        # Get all chunks
        all_chunks = []
        for filename, chunks in self.documents.items():
            all_chunks.extend(chunks)
        
        # Compute TF-IDF and find similar chunks
        corpus = all_chunks + [query]
        tfidf_matrix = self.vectorizer.fit_transform(corpus)
        
        # Calculate similarity scores
        from sklearn.metrics.pairwise import cosine_similarity
        query_vector = tfidf_matrix[-1]
        chunk_vectors = tfidf_matrix[:-1]
        
        similarities = cosine_similarity(query_vector, chunk_vectors)[0]
        
        # Return top-k chunks with scores
        top_indices = similarities.argsort()[-top_k:][::-1]
        return [(all_chunks[i], similarities[i]) 
                for i in top_indices if similarities[i] > 0]
```

### Custom System Integration

**Example: Integrate with a web framework**

```python
from flask import Flask, request, jsonify
from chat_system import ChatSystem
import os
from dotenv import load_dotenv

app = Flask(__name__)
load_dotenv()

# Initialize chat system (could be per-user session)
chat = ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    data = request.json
    user_message = data.get('message')
    use_rag = data.get('use_rag', False)
    
    result = chat.send_message(user_message, use_rag=use_rag)
    
    return jsonify({
        'success': result['success'],
        'response': result['response'],
        'tokens': result.get('tokens', {}),
        'api_calls': result.get('api_call_count', 0)
    })

@app.route('/api/documents', methods=['POST'])
def add_document():
    file_path = request.json.get('file_path')
    result = chat.add_document(file_path)
    return jsonify(result)

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify(chat.get_conversation_summary())

if __name__ == '__main__':
    app.run(debug=True)
```

### Custom Message Formatting

**Example: Format responses in markdown**

```python
class FormattedChatSystem(ChatSystem):
    def format_response(self, response: str) -> str:
        """Format response in markdown."""
        # Add markdown formatting
        formatted = f"```\n{response}\n```"
        return formatted
    
    def send_message(self, user_input, use_rag=None):
        result = super().send_message(user_input, use_rag)
        if result['success']:
            result['response'] = self.format_response(result['response'])
        return result
```

## Integration Examples

### Django Integration

```python
# chat_views.py
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from chat_system import ChatSystem
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize per user session
def get_user_chat(user_id):
    # Could store in cache or database
    return ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

@require_http_methods(["POST"])
def send_message(request):
    user_id = request.user.id
    chat = get_user_chat(user_id)
    
    data = json.loads(request.body)
    result = chat.send_message(data['message'])
    
    return JsonResponse(result)
```

### FastAPI Integration

```python
# main.py
from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel
from chat_system import ChatSystem
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
chat = ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

class MessageRequest(BaseModel):
    message: str
    use_rag: bool = False

@app.post("/chat")
async def chat_endpoint(request: MessageRequest):
    result = chat.send_message(request.message, use_rag=request.use_rag)
    return result

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    # Save uploaded file
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    # Add to RAG
    result = chat.add_document(file_path)
    return result
```

## Performance Optimization

### Caching Response

```python
from functools import lru_cache

class CachedChatSystem(ChatSystem):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.response_cache = {}
    
    def send_message(self, user_input, use_rag=None):
        # Check cache
        cache_key = hash(user_input)
        if cache_key in self.response_cache:
            self.cache_hits += 1
            return self.response_cache[cache_key]
        
        # Get response
        self.cache_misses += 1
        result = super().send_message(user_input, use_rag)
        
        # Store in cache (limit size)
        if len(self.response_cache) < 1000:
            self.response_cache[cache_key] = result
        
        return result
```

### Batch Processing

```python
def batch_chat(chat: ChatSystem, messages: List[str]) -> List[Dict]:
    """Process multiple messages efficiently."""
    results = []
    for message in messages:
        result = chat.send_message(message)
        results.append(result)
    
    # Return statistics
    return {
        'results': results,
        'total_tokens': chat.total_tokens_used,
        'total_api_calls': chat.api_call_count,
        'efficiency': chat.get_efficiency_report()
    }
```

### Asynchronous Processing

```python
import asyncio
from openai import AsyncOpenAI

class AsyncChatSystem(ChatSystem):
    def __init__(self, api_key=None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.async_client = AsyncOpenAI(api_key=api_key)
    
    async def send_message_async(self, user_input, use_rag=None):
        """Async version of send_message."""
        # ... augment with RAG ...
        
        response = await self.async_client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            temperature=0.7,
            max_tokens=2000
        )
        
        # ... process response ...
        return result
```

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. High Token Usage

**Problem**: Each message uses too many tokens.

**Solutions**:
```python
# Reduce history size
chat.chat_settings['max_history_tokens'] = 2000

# Use RAG more effectively
chat.use_rag = True

# For very long responses, adjust:
config.py: max_tokens = 1000  # was 2000

# Check efficiency
report = chat.get_efficiency_report()
print(f"Avg tokens/call: {report['avg_tokens_per_call']}")
```

#### 2. Poor RAG Results

**Problem**: Retrieved documents aren't relevant.

**Solutions**:
```python
# Lower similarity threshold
from config import MIN_SIMILARITY_THRESHOLD
config.MIN_SIMILARITY_THRESHOLD = 0.2

# Get more chunks
result = rag.retrieve_relevant_chunks(query, top_k=10)

# Check document quality
status = rag.get_status()
print(f"Total chunks: {status['total_chunks']}")

# Try custom similarity function
# See "Custom Similarity Metrics" section above
```

#### 3. Memory Issues with Large Documents

**Problem**: System uses excessive memory.

**Solutions**:
```python
# Reduce chunk size
from config import MAX_CHUNK_SIZE
config.MAX_CHUNK_SIZE = 200  # was 500

# Limit concurrent documents
if len(rag.documents) > 10:
    rag.clear_documents()
    # Reload only needed documents

# Monitor memory
import tracemalloc
tracemalloc.start()
# ... run operations ...
current, peak = tracemalloc.get_traced_memory()
print(f"Current: {current/1e6:.1f}MB; Peak: {peak/1e6:.1f}MB")
```

#### 4. API Rate Limiting

**Problem**: Getting rate limit errors from OpenAI.

**Solutions**:
```python
import time
from openai import RateLimitError

def send_message_with_retry(chat, message, max_retries=3):
    for attempt in range(max_retries):
        try:
            return chat.send_message(message)
        except RateLimitError:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # exponential backoff
                print(f"Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
```

### Debug Logging

```python
import logging

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('chat_system')

# Use in your code:
class ChatSystem:
    def send_message(self, user_input, use_rag=None):
        logger.debug(f"Processing message: {user_input[:50]}...")
        # ... rest of method ...
        logger.info(f"Response generated, {result['tokens']['total']} tokens used")
```

---

**For additional support, check the main README.md and test_suite.py for reference implementations.**
