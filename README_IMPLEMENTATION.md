# AI Chat System with RAG and Conversation History

A comprehensive, production-ready AI chat application built with Python and OpenAI's API. Includes conversation history management, Retrieval-Augmented Generation (RAG), file attachment support, and efficiency optimization.

## 🌟 Features

### 1. **Intelligent Chat Interface**
- Multi-turn conversation support with full history management
- Seamless OpenAI SDK integration
- Multiple model support (GPT-4o, GPT-4o-mini, GPT-4-turbo, etc.)
- Error handling and graceful failure recovery

### 2. **Conversation History Management**
- Maintains complete conversation history with metadata
- Automatic history trimming to stay within token limits
- Session tracking with unique IDs
- Export/import conversations in JSON format
- Efficient message caching to reduce redundant processing

### 3. **Retrieval-Augmented Generation (RAG)**
- Load and process documents (TXT, MD, JSON, CSV, PDF)
- Intelligent document chunking with configurable overlap
- Semantic relevance matching using similarity scoring
- Context-aware retrieval to augment user queries
- Token-efficient document representation

### 4. **File Attachment Support**
- Load multiple document types into context
- Automatic document validation and size checking
- Content extraction and preprocessing
- Document metadata tracking
- Smart context window integration

### 5. **Efficiency Optimization**
- Token usage tracking per API call
- Conversation history compression
- Similarity-based document filtering
- Batch processing support
- Performance metrics and efficiency reporting

## 📋 Project Structure

```
MJ_chatbot/
├── chat_system.py          # Main chat application class
├── rag_engine.py           # Retrieval-Augmented Generation pipeline
├── utils.py                # Utility functions (file handling, tokenization)
├── config.py               # Configuration and constants
├── example_chat.py         # Interactive chat application example
├── requirements.txt        # Python dependencies
├── .env                    # Environment configuration (API keys)
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- pip package manager

### Installation

1. **Clone or download the project:**
   ```bash
   cd MJ_chatbot
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your API key:**
   - Open `.env` file
   - Replace `your-api-key-here` with your actual OpenAI API key:
     ```
     OPENAI_API_KEY=sk-your-actual-api-key
     ```
   - Save the file

5. **Run the chat application:**
   ```bash
   python example_chat.py
   ```

## 💬 Interactive Commands

The chat application supports several commands:

### Navigation & Control
- `/quit` - Exit the chat and show session summary
- `/clear` - Clear conversation history
- `/help` - Show available commands

### Model Management
- `/models` - List available OpenAI models
- `/model <name>` - Switch to a different model (e.g., `/model gpt-4o`)

### Conversation Management
- `/history` - Display conversation history
- `/status` - Show detailed system and RAG status
- `/save [path]` - Export conversation to JSON file
- `/load <path>` - Load a previously saved conversation

### Document Management
- `/addfile <path>` - Add a document to the RAG pipeline
- `/rag on|off` - Enable or disable RAG for responses

## 📖 Usage Examples

### Basic Chat

```python
from chat_system import ChatSystem
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('OPENAI_API_KEY')

# Initialize chat system
chat = ChatSystem(api_key=api_key)

# Send a message
response = chat.send_message("What is machine learning?")
print(response['response'])

# Show efficiency metrics
print(chat.get_efficiency_report())
```

### Using RAG with Documents

```python
from chat_system import ChatSystem
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('OPENAI_API_KEY')

# Initialize chat system
chat = ChatSystem(api_key=api_key)

# Add documents to RAG pipeline
result1 = chat.add_document("documentation.pdf")
result2 = chat.add_document("company_policy.txt")

print(f"Loaded {result1['chunks']} chunks from documentation")
print(f"Loaded {result2['chunks']} chunks from policy")

# Send message with RAG context
response = chat.send_message(
    "What is our return policy?",
    use_rag=True
)
```

### Conversation Persistence

```python
from chat_system import ChatSystem

chat = ChatSystem(api_key=api_key)

# Have a conversation
chat.send_message("Who won the 2024 World Cup?")
chat.send_message("What countries were in the finals?")

# Export conversation
export_path = chat.export_conversation("my_conversation.json")

# Later, load it back
chat.load_conversation("my_conversation.json")

# Continue the conversation
response = chat.send_message("Tell me about their playing style")
```

### Monitoring Efficiency

```python
from chat_system import ChatSystem

chat = ChatSystem(api_key=api_key)

# Have a conversation
for i in range(5):
    chat.send_message(f"Question {i}")

# Get efficiency report
efficiency = chat.get_efficiency_report()
print(f"Total API calls: {efficiency['api_calls']}")
print(f"Total tokens used: {efficiency['total_tokens']}")
print(f"Avg tokens per call: {efficiency['avg_tokens_per_call']:.1f}")
print(f"Session duration: {efficiency['session_duration']:.1f}s")
```

## 🔧 Configuration

Edit `config.py` to customize system behavior:

### Chat Configuration
```python
DEFAULT_MODEL = "gpt-4o-mini"  # Which model to use
MAX_CHAT_HISTORY_TOKENS = 4000  # Max tokens kept in history
TOKEN_BUFFER = 500              # Buffer for response tokens
CONTEXT_WINDOW_LIMIT = 128000   # Model's max token limit
```

### RAG Configuration
```python
MAX_CHUNK_SIZE = 500            # Characters per chunk
CHUNK_OVERLAP = 50              # Overlap between chunks
MAX_RETRIEVED_CHUNKS = 5        # Max chunks to retrieve per query
MIN_SIMILARITY_THRESHOLD = 0.3  # Minimum relevance score
```

### Efficiency Settings
```python
CACHE_ENABLED = True            # Enable response caching
MAX_FILE_SIZE_MB = 50           # Max file upload size
```

## 📊 Architecture Overview

### ChatSystem (Main Class)
- Manages conversation flow
- Handles API communication with OpenAI
- Tracks conversation history and metadata
- Manages efficiency metrics

### RAGEngine (Document Processing)
- Loads documents from various formats
- Chunks documents for efficient retrieval
- Calculates semantic similarity
- Retrieves relevant context
- Augments queries with document context

### Utils (Helper Functions)
- Document loading and parsing
- Text chunking and normalization
- Token estimation
- Similarity calculations
- File validation

## 🎯 Key Design Decisions

### 1. **Efficient Token Management**
- Conversation history is automatically trimmed when approaching token limits
- Documents are chunked to allow selective context inclusion
- Token counting helps optimize API calls

### 2. **Smart Document Retrieval**
- Uses simple word-overlap similarity for fast retrieval
- Filters chunks by minimum relevance threshold
- Limits context to avoid token waste
- Maintains document metadata for traceability

### 3. **Flexible Architecture**
- Easy to switch between models
- Modular design allows RAG to be enabled/disabled
- Supports custom system prompts
- Extendable for additional document formats

### 4. **Production-Ready Error Handling**
- Validates files before loading
- Catches and reports API errors gracefully
- Provides detailed error messages
- Maintains chat state on errors

## 📈 Token Usage Optimization

The system optimizes token usage through several mechanisms:

1. **History Trimming**: Removes oldest messages when history exceeds token limits
2. **Selective RAG**: Only includes relevant document chunks
3. **Similarity Filtering**: Excludes low-relevance documents
4. **Batch Processing**: Reduces API overhead for multiple queries
5. **Metrics Tracking**: Monitors and reports token efficiency

Example efficiency metrics:
```
API Calls: 10
Total Tokens: 8,432
Avg Tokens/Call: 843.2
RAG Context Tokens: 2,150
Session Duration: 45.3s
```

## 🔐 Security Considerations

1. **API Key Management**
   - Never commit `.env` file to version control
   - Use environment variables for production
   - Rotate keys periodically

2. **File Handling**
   - Validates file existence and size limits
   - Prevents path traversal attacks
   - Handles file encoding safely

3. **Data Privacy**
   - Conversations stored locally by default
   - Exported files are unencrypted (consider encryption for sensitive data)

## 🐛 Troubleshooting

### "OPENAI_API_KEY not set"
- Make sure `.env` file exists in the project directory
- Verify your API key is correct and not expired
- Check that `python-dotenv` is installed

### "File not found" errors
- Use absolute or relative paths from the project directory
- Check file permissions
- Verify file format is supported (TXT, MD, JSON, CSV, PDF)

### Poor RAG results
- Check that documents are relevant to your queries
- Increase `MAX_RETRIEVED_CHUNKS` in config.py
- Lower `MIN_SIMILARITY_THRESHOLD` for more results

### Token limit exceeded errors
- Reduce `MAX_CHAT_HISTORY_TOKENS` in config.py
- Clear conversation history with `/clear`
- Use smaller documents or more focused queries

## 📝 Advanced Usage

### Custom System Message

```python
custom_prompt = """You are a technical support specialist for Acme Corp.
You have access to our documentation and help customers solve problems.
Always be professional and helpful."""

chat = ChatSystem(api_key=api_key, system_message=custom_prompt)
```

### Batch Processing Multiple Documents

```python
from pathlib import Path

document_dir = Path("documents")
for doc_file in document_dir.glob("*.txt"):
    result = chat.add_document(str(doc_file))
    print(f"Loaded: {doc_file.name} - {result['chunks']} chunks")

# Now all documents are available for RAG
response = chat.send_message("What do you recommend?", use_rag=True)
```

### Performance Monitoring

```python
# Track efficiency over time
initial_status = chat.get_conversation_summary()

for i in range(10):
    response = chat.send_message(f"Question {i}")
    
    if i % 5 == 0:
        efficiency = chat.get_efficiency_report()
        print(f"After {i} messages: {efficiency['avg_tokens_per_call']:.1f} tokens/call")
```

## 📚 Supported Document Formats

| Format | Extension | Support |
|--------|-----------|---------|
| Plain Text | `.txt` | ✅ Full |
| Markdown | `.md` | ✅ Full |
| JSON | `.json` | ✅ Full |
| CSV | `.csv` | ✅ Full |
| PDF | `.pdf` | ✅ Full* |

*PDF support requires: `pip install PyPDF2`

## 🧪 Testing the System

### Simple Test Script

```python
from chat_system import ChatSystem
import os
from dotenv import load_dotenv

load_dotenv()
chat = ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

# Test 1: Basic chat
print("Test 1: Basic chat")
response = chat.send_message("Hello! How are you?")
assert response['success'], "Basic chat failed"
print("✓ Passed")

# Test 2: History management
print("Test 2: History management")
for i in range(3):
    chat.send_message(f"Message {i}")
assert len(chat.conversation_history) == 4, "History not maintained"
print("✓ Passed")

# Test 3: Token tracking
print("Test 3: Token tracking")
efficiency = chat.get_efficiency_report()
assert efficiency['total_tokens'] > 0, "Tokens not tracked"
print("✓ Passed")

print("\nAll tests passed! ✅")
```

## 📞 Support & Contribution

For issues, questions, or suggestions:
1. Check the troubleshooting section
2. Review the configuration options
3. Check OpenAI's [API documentation](https://platform.openai.com/docs)

## 📄 License

This project is provided as-is for educational and commercial purposes.

## 🙏 Acknowledgments

Built with:
- [OpenAI Python SDK](https://github.com/openai/openai-python)
- [python-dotenv](https://github.com/theskumar/python-dotenv)

---

**Happy chatting! 🚀** Feel free to customize and extend this system for your specific needs.
