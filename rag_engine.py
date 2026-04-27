"""
RAG (Retrieval-Augmented Generation) Engine
Handles document loading, chunking, retrieval, and context augmentation
"""

from typing import List, Dict, Tuple, Optional
from utils import (
    load_document, chunk_document, calculate_similarity,
    estimate_tokens, format_document_context, is_file_valid, clean_text
)
from config import (
    MAX_CHUNK_SIZE, CHUNK_OVERLAP, MAX_RETRIEVED_CHUNKS,
    MIN_SIMILARITY_THRESHOLD, SUPPORTED_FORMATS, MAX_FILE_SIZE_MB
)


class RAGEngine:
    """
    Retrieval-Augmented Generation Engine for document-based context enhancement.
    """
    
    def __init__(self):
        """Initialize the RAG engine."""
        self.documents: Dict[str, List[str]] = {}  # filename -> chunks
        self.chunk_metadata: List[Dict] = []  # metadata for each chunk
        self.total_doc_tokens = 0
    
    def add_document(self, file_path: str, include_filename: bool = True) -> Dict:
        """
        Load and process a document for RAG.
        
        Args:
            file_path: Path to the document file
            include_filename: Whether to include filename in chunks metadata
            
        Returns:
            Dictionary with processing results
        """
        # Validate file
        valid, error = is_file_valid(file_path, MAX_FILE_SIZE_MB)
        if not valid:
            return {
                'success': False,
                'error': error,
                'file': file_path
            }
        
        try:
            # Load document
            content = load_document(file_path)
            
            # Get filename
            filename = file_path.split('/')[-1].split('\\')[-1]
            
            # Chunk the document
            chunks = chunk_document(content, MAX_CHUNK_SIZE, CHUNK_OVERLAP)
            
            # Store chunks
            self.documents[filename] = chunks
            
            # Update metadata
            tokens_added = 0
            for idx, chunk in enumerate(chunks):
                tokens = estimate_tokens(chunk)
                tokens_added += tokens
                
                self.chunk_metadata.append({
                    'source': filename,
                    'chunk_id': idx,
                    'tokens': tokens,
                    'content': chunk[:100] + "..."  # preview
                })
            
            self.total_doc_tokens += tokens_added
            
            return {
                'success': True,
                'file': filename,
                'chunks': len(chunks),
                'tokens': tokens_added,
                'preview': chunks[0][:200] if chunks else "No content"
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'file': file_path
            }
    
    def retrieve_relevant_chunks(self, query: str, top_k: int = MAX_RETRIEVED_CHUNKS) -> List[Tuple[str, float]]:
        """
        Retrieve the most relevant document chunks for a query.
        
        Args:
            query: User query
            top_k: Number of top chunks to retrieve
            
        Returns:
            List of (chunk_text, similarity_score) tuples
        """
        if not self.documents:
            return []
        
        # Flatten all chunks
        all_chunks = []
        for filename, chunks in self.documents.items():
            for idx, chunk in enumerate(chunks):
                all_chunks.append((chunk, filename, idx))
        
        if not all_chunks:
            return []
        
        # Calculate similarity scores
        scores = []
        for chunk, filename, idx in all_chunks:
            similarity = calculate_similarity(query, chunk)
            if similarity >= MIN_SIMILARITY_THRESHOLD:
                scores.append((chunk, similarity, filename, idx))
        
        # Sort by similarity and return top-k
        scores.sort(key=lambda x: x[1], reverse=True)
        return [(chunk, score) for chunk, score, _, _ in scores[:top_k]]
    
    def augment_prompt_with_context(self, query: str, max_context_tokens: int = 2000) -> Tuple[str, int]:
        """
        Augment a user query with relevant document context.
        
        Args:
            query: Original user query
            max_context_tokens: Maximum tokens to use for context
            
        Returns:
            Tuple of (augmented_query, context_tokens_used)
        """
        if not self.documents:
            return query, 0
        
        # Retrieve relevant chunks
        relevant_chunks = self.retrieve_relevant_chunks(query)
        
        if not relevant_chunks:
            return query, 0
        
        # Build context with token limit
        context_parts = []
        tokens_used = 0
        
        for chunk, score in relevant_chunks:
            chunk_tokens = estimate_tokens(chunk)
            if tokens_used + chunk_tokens <= max_context_tokens:
                context_parts.append((chunk, score))
                tokens_used += chunk_tokens
            else:
                break
        
        if not context_parts:
            return query, 0
        
        # Format context
        context_str = format_document_context(context_parts)
        
        # Augment original query
        augmented_query = f"{context_str}\nUser Query: {query}"
        
        return augmented_query, tokens_used
    
    def get_status(self) -> Dict:
        """
        Get information about loaded documents.
        
        Returns:
            Dictionary with status information
        """
        return {
            'documents_loaded': len(self.documents),
            'total_chunks': len(self.chunk_metadata),
            'total_doc_tokens': self.total_doc_tokens,
            'documents': {
                filename: {
                    'chunks': len(chunks),
                    'tokens': sum(estimate_tokens(c) for c in chunks)
                }
                for filename, chunks in self.documents.items()
            }
        }
    
    def clear_documents(self):
        """Clear all loaded documents."""
        self.documents.clear()
        self.chunk_metadata.clear()
        self.total_doc_tokens = 0
