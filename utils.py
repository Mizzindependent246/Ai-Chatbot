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
    Calculate TF-IDF weighted cosine similarity between two texts.
    Significantly better than plain Jaccard for RAG retrieval because it:
    - Down-weights common stop words automatically via IDF
    - Rewards rare, meaningful terms that appear in both texts
    - Produces higher scores for genuinely relevant chunks

    Args:
        text1: First text (typically the user query)
        text2: Second text (typically a document chunk)

    Returns:
        Similarity score between 0 and 1
    """
    import math

    # Common English stop words to down-weight
    STOP_WORDS = {
        'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
        'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'may', 'might', 'shall', 'can', 'this', 'that',
        'these', 'those', 'it', 'its', 'as', 'if', 'not', 'no', 'so', 'up',
        'out', 'about', 'into', 'than', 'then', 'what', 'which', 'who', 'how',
        'all', 'each', 'any', 'both', 'more', 'also', 'just', 'we', 'our',
        'you', 'your', 'they', 'their', 'i', 'my', 'me', 'he', 'she', 'his',
        'her', 'us', 'them', 'there', 'here', 'when', 'where', 'why'
    }

    def tokenize(text: str):
        return re.findall(r'\b[a-z]{2,}\b', text.lower())

    def term_freq(tokens):
        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        total = len(tokens) if tokens else 1
        return {t: count / total for t, count in tf.items()}

    tokens1 = tokenize(text1)
    tokens2 = tokenize(text2)

    if not tokens1 or not tokens2:
        return 0.0

    tf1 = term_freq(tokens1)
    tf2 = term_freq(tokens2)

    # Vocabulary union
    vocab = set(tf1.keys()) | set(tf2.keys())

    # IDF approximation: stop words get low weight, rare words get high weight
    # We use a simple 2-document corpus (text1 and text2) for IDF
    def idf(term):
        if term in STOP_WORDS:
            return 0.1  # heavily down-weight stop words
        in_doc1 = 1 if term in tf1 else 0
        in_doc2 = 1 if term in tf2 else 0
        df = in_doc1 + in_doc2
        # IDF = log((N+1) / (df+1)) + 1  (smoothed)
        return math.log((3) / (df + 1)) + 1

    # Build TF-IDF vectors
    vec1 = {t: tf1.get(t, 0) * idf(t) for t in vocab}
    vec2 = {t: tf2.get(t, 0) * idf(t) for t in vocab}

    # Cosine similarity
    dot = sum(vec1[t] * vec2[t] for t in vocab)
    mag1 = math.sqrt(sum(v * v for v in vec1.values()))
    mag2 = math.sqrt(sum(v * v for v in vec2.values()))

    if mag1 == 0 or mag2 == 0:
        return 0.0

    return dot / (mag1 * mag2)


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
