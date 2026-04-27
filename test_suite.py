"""
Comprehensive testing and validation suite for the AI Chat System
"""

import os
import json
import tempfile
from pathlib import Path
from dotenv import load_dotenv
from chat_system import ChatSystem
from rag_engine import RAGEngine
from utils import (
    chunk_document, calculate_similarity, estimate_tokens,
    load_document, is_file_valid, clean_text
)


class TestSuite:
    """Test suite for the chat system components."""
    
    def __init__(self, verbose=True):
        """Initialize test suite."""
        self.verbose = verbose
        self.passed = 0
        self.failed = 0
        self.total = 0
    
    def log(self, message):
        """Log test message if verbose."""
        if self.verbose:
            print(message)
    
    def assert_true(self, condition, test_name):
        """Assert that condition is true."""
        self.total += 1
        if condition:
            self.passed += 1
            self.log(f"  ✓ {test_name}")
        else:
            self.failed += 1
            self.log(f"  ✗ {test_name}")
    
    def assert_equal(self, actual, expected, test_name):
        """Assert that actual equals expected."""
        self.assert_true(actual == expected, f"{test_name} (expected {expected}, got {actual})")
    
    def assert_greater(self, actual, threshold, test_name):
        """Assert that actual is greater than threshold."""
        self.assert_true(actual > threshold, f"{test_name} (expected > {threshold}, got {actual})")
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {self.total}")
        print(f"Passed: {self.passed} ✓")
        print(f"Failed: {self.failed} ✗")
        print(f"Success Rate: {(self.passed/self.total*100):.1f}%")
        print("="*60 + "\n")
        return self.failed == 0


def test_utils(suite: TestSuite):
    """Test utility functions."""
    print("\n" + "="*60)
    print("TESTING UTILS MODULE")
    print("="*60)
    
    # Test token estimation
    test_text = "The quick brown fox jumps over the lazy dog"
    tokens = estimate_tokens(test_text)
    suite.assert_greater(tokens, 0, "Token estimation works")
    
    # Test text chunking
    long_text = "word " * 1000  # 5000 characters
    chunks = chunk_document(long_text, 500, 50)
    suite.assert_greater(len(chunks), 1, "Document chunking creates multiple chunks")
    
    # Test similarity calculation
    text1 = "The cat sat on the mat"
    text2 = "The cat sat on the mat"
    text3 = "The dog ran in the park"
    
    sim_identical = calculate_similarity(text1, text2)
    sim_different = calculate_similarity(text1, text3)
    
    suite.assert_true(sim_identical > sim_different, "Similarity scores higher for similar texts")
    
    # Test text cleaning
    dirty_text = "  Multiple   spaces   test  "
    clean = clean_text(dirty_text)
    suite.assert_true(len(clean) < len(dirty_text), "Text cleaning removes extra spaces")


def test_file_handling(suite: TestSuite):
    """Test file handling functions."""
    print("\n" + "="*60)
    print("TESTING FILE HANDLING")
    print("="*60)
    
    # Create temporary test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Test text file
        txt_path = Path(tmpdir) / "test.txt"
        txt_path.write_text("This is a test document.")
        
        content = load_document(str(txt_path))
        suite.assert_true("test document" in content, "Text file loading works")
        
        # Test JSON file
        json_path = Path(tmpdir) / "test.json"
        json_path.write_text(json.dumps({"key": "value", "number": 42}))
        
        content = load_document(str(json_path))
        suite.assert_true("key" in content or "value" in content, "JSON file loading works")
        
        # Test file validation
        valid, error = is_file_valid(str(txt_path))
        suite.assert_true(valid, "Valid files pass validation")
        
        # Test non-existent file
        valid, error = is_file_valid(str(Path(tmpdir) / "nonexistent.txt"))
        suite.assert_true(not valid, "Non-existent files fail validation")


def test_rag_engine(suite: TestSuite):
    """Test RAG engine functionality."""
    print("\n" + "="*60)
    print("TESTING RAG ENGINE")
    print("="*60)
    
    rag = RAGEngine()
    
    # Create test documents
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create document 1
        doc1_path = Path(tmpdir) / "doc1.txt"
        doc1_path.write_text("Python is a programming language. It is widely used for data science and web development.")
        
        # Create document 2
        doc2_path = Path(tmpdir) / "doc2.txt"
        doc2_path.write_text("Machine learning is a subset of artificial intelligence. It enables computers to learn from data.")
        
        # Add documents
        result1 = rag.add_document(str(doc1_path))
        suite.assert_true(result1['success'], "Document 1 added successfully")
        suite.assert_greater(result1['chunks'], 0, "Document 1 created chunks")
        
        result2 = rag.add_document(str(doc2_path))
        suite.assert_true(result2['success'], "Document 2 added successfully")
        
        # Test retrieval
        query = "What is machine learning?"
        relevant = rag.retrieve_relevant_chunks(query, top_k=2)
        suite.assert_greater(len(relevant), 0, "Retrieval returns relevant chunks")
        
        # Test context augmentation
        augmented, tokens = rag.augment_prompt_with_context(query)
        suite.assert_true(len(augmented) > len(query), "Augmentation adds context")
        suite.assert_greater(tokens, 0, "Context uses tokens")
        
        # Test status
        status = rag.get_status()
        suite.assert_equal(status['documents_loaded'], 2, "Status shows correct document count")
        suite.assert_greater(status['total_chunks'], 0, "Status shows chunk count")


def test_chat_system_basic(suite: TestSuite):
    """Test basic chat system functionality."""
    print("\n" + "="*60)
    print("TESTING CHAT SYSTEM - BASIC")
    print("="*60)
    
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        suite.log("⚠️  API key not found, skipping chat system tests")
        return
    
    try:
        # Initialize chat system
        chat = ChatSystem(api_key=api_key)
        suite.assert_true(chat is not None, "Chat system initialized")
        suite.assert_true(chat.session_id != "", "Session ID generated")
        suite.assert_equal(len(chat.messages), 0, "Chat starts with empty messages")
        
        # Test model selection
        chat.set_model("gpt-4o-mini")
        suite.assert_equal(chat.model, "gpt-4o-mini", "Model can be changed")
        
        # Test system message
        custom_msg = "You are a helpful assistant."
        chat.set_system_message(custom_msg)
        suite.assert_equal(chat.system_message, custom_msg, "System message can be updated")
        
        # Test conversation export/import
        with tempfile.TemporaryDirectory() as tmpdir:
            export_path = chat.export_conversation(str(Path(tmpdir) / "test.json"))
            suite.assert_true(Path(export_path).exists(), "Conversation exported to file")
        
        suite.log("  ✓ Basic chat functionality works (API tests skipped for cost)")
    
    except Exception as e:
        suite.log(f"  ✗ Chat system test failed: {str(e)}")
        suite.failed += 1
        suite.total += 7


def test_efficiency_tracking(suite: TestSuite):
    """Test efficiency tracking functionality."""
    print("\n" + "="*60)
    print("TESTING EFFICIENCY TRACKING")
    print("="*60)
    
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        suite.log("⚠️  API key not found, skipping efficiency tests")
        return
    
    try:
        chat = ChatSystem(api_key=api_key)
        
        # Test metrics initialization
        suite.assert_equal(chat.api_call_count, 0, "API call count starts at 0")
        suite.assert_equal(chat.total_tokens_used, 0, "Token count starts at 0")
        
        # Test efficiency report structure
        report = chat.get_efficiency_report()
        suite.assert_true('api_calls' in report, "Efficiency report has api_calls")
        suite.assert_true('total_tokens' in report, "Efficiency report has total_tokens")
        suite.assert_true('avg_tokens_per_call' in report, "Efficiency report has avg_tokens_per_call")
        
        suite.log("  ✓ Efficiency tracking initialized correctly")
    
    except Exception as e:
        suite.log(f"  ✗ Efficiency test failed: {str(e)}")
        suite.failed += 2
        suite.total += 5


def run_all_tests():
    """Run all tests."""
    suite = TestSuite(verbose=True)
    
    print("\n" + "="*60)
    print("   AI CHAT SYSTEM TEST SUITE")
    print("="*60)
    
    test_utils(suite)
    test_file_handling(suite)
    test_rag_engine(suite)
    test_chat_system_basic(suite)
    test_efficiency_tracking(suite)
    
    success = suite.print_summary()
    
    if success:
        print("✅ All tests passed! System is ready to use.\n")
    else:
        print("⚠️  Some tests failed. Check configuration and try again.\n")
    
    return success


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
