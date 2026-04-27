"""
Utility functions for the AI Chat System
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Tuple
import re

def load_document(file_path: str) -> str:
    """
    Load document content from various file formats.
    
    Args:
        file_path: Path to the document file
        
    Returns:
        Content of the document as a string
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Text files
    if path.suffix in ['.txt', '.md']:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    # JSON files
    elif path.suffix == '.json':
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return json.dumps(data, indent=2)
    
    # CSV files
    elif path.suffix == '.csv':
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    # PDF files (basic text extraction)
    elif path.suffix == '.pdf':
        try:
            import PyPDF2
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except ImportError:
            raise ImportError("PyPDF2 is required for PDF support. Install with: pip install PyPDF2")
    
    # DOCX files (Word documents)
    elif path.suffix == '.docx':
        try:
            from docx import Document
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            # Also extract text from tables if present
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + "\n"
            return text
        except ImportError:
            raise ImportError("python-docx is required for DOCX support. Install with: pip install python-docx")
    
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")


def chunk_document(text: str, chunk_size: int, overlap: int) -> List[str]:
    """
    Split document text into overlapping chunks.
    
    Args:
        text: Document content
        chunk_size: Maximum size of each chunk in characters
        overlap: Number of characters to overlap between chunks
        
    Returns:
        List of text chunks
    """
    if not text or chunk_size <= 0:
        return []
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end]
        chunks.append(chunk.strip())
        
        # Move start position by chunk_size - overlap
        start += chunk_size - overlap
    
    return [c for c in chunks if c]  # Remove empty chunks


def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate simple similarity between two texts (word overlap).
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score between 0 and 1
    """
    # Convert to lowercase and split into words
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    # Calculate Jaccard similarity
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    return intersection / union if union > 0 else 0.0


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for text (rough approximation).
    OpenAI typically uses ~4 characters per token.
    
    Args:
        text: Text to estimate tokens for
        
    Returns:
        Estimated token count
    """
    return len(text) // 4


def format_document_context(chunks: List[Tuple[str, float]]) -> str:
    """
    Format retrieved document chunks into context string.
    
    Args:
        chunks: List of (chunk_text, similarity_score) tuples
        
    Returns:
        Formatted context string
    """
    if not chunks:
        return ""
    
    context = "RELEVANT DOCUMENTS:\n\n"
    for idx, (chunk, score) in enumerate(chunks, 1):
        context += f"--- Document Excerpt {idx} (Relevance: {score:.2%}) ---\n"
        context += chunk + "\n\n"
    
    return context


def is_file_valid(file_path: str, max_size_mb: int = 50) -> Tuple[bool, str]:
    """
    Validate if file exists and meets size requirements.
    
    Args:
        file_path: Path to the file
        max_size_mb: Maximum file size in MB
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    path = Path(file_path)
    
    if not path.exists():
        return False, f"File not found: {file_path}"
    
    if not path.is_file():
        return False, f"Path is not a file: {file_path}"
    
    file_size_mb = path.stat().st_size / (1024 * 1024)
    if file_size_mb > max_size_mb:
        return False, f"File size ({file_size_mb:.2f}MB) exceeds limit ({max_size_mb}MB)"
    
    return True, ""


def clean_text(text: str) -> str:
    """
    Clean and normalize text for processing.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep punctuation
    text = re.sub(r'[^\w\s\.\,\!\?\-\:]', '', text)
    return text.strip()
