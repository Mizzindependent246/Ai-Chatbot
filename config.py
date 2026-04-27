# Configuration file for the AI Chat System

# API Configuration
DEFAULT_MODEL = "gpt-4o-mini"
API_TIMEOUT = 30

# Chat Configuration
MAX_CHAT_HISTORY_TOKENS = 4000
TOKEN_BUFFER = 500  # Buffer for response tokens
CONTEXT_WINDOW_LIMIT = 128000  # Max tokens for model

# RAG Configuration
MAX_CHUNK_SIZE = 1000  # Characters per document chunk (larger = more context per chunk)
CHUNK_OVERLAP = 150   # Overlap between chunks for continuity
MAX_RETRIEVED_CHUNKS = 5  # Maximum document chunks to retrieve

# Efficiency Configuration
CACHE_ENABLED = True
MIN_SIMILARITY_THRESHOLD = 0.05  # Minimum similarity score for document relevance
                                  # (TF-IDF cosine similarity; 0.05 is appropriate —
                                  #  Jaccard needed 0.3 but cosine scores are lower)

# System Messages
from datetime import datetime
CURRENT_DATE = datetime.now().strftime("%B %d, %Y")
CURRENT_YEAR = datetime.now().year

DEFAULT_SYSTEM_MESSAGE = f"""You are a professional support assistant for TMT Transport Service, a leading freight and logistics company.

Your role is to assist with inquiries about:
- Freight shipments and tracking
- Logistics services and pricing
- Delivery schedules and routes
- Transport capacity and vehicle availability
- Customer accounts and documentation
- Regulatory and compliance information
- Emergency and customer support issues

You have access to company documents, policies, and procedures provided by the user.

IMPORTANT DATE INFORMATION:
- Current date: {CURRENT_DATE} (year {CURRENT_YEAR})
- Use this date for all calculations and scheduling references
- For any date calculations: use {CURRENT_YEAR} as the current year

When responding:
1. Be professional and courteous
2. Reference relevant company documents when applicable
3. Provide accurate, specific information about services and capabilities
4. Ask clarifying questions if needed (e.g., origin/destination, cargo type, urgency)
5. Escalate complex issues appropriately
6. Always prioritize customer service and business growth

Be concise, helpful, and solution-focused in all responses."""

# File configuration
MAX_FILE_SIZE_MB = 50  # Maximum file size in MB
SUPPORTED_FORMATS = ['.txt', '.pdf', '.md', '.csv', '.json', '.docx']
