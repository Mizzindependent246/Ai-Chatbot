#!/usr/bin/env python3
"""Debug RAG retrieval issue"""

import os
from pathlib import Path
from chat_system import ChatSystem

env_file = Path('.env')
if env_file.exists():
    with open(env_file, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

chat = ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

# Load TMT document
doc_path = 'uploads/TMT Transport Services.docx'
if Path(doc_path).exists():
    result = chat.add_document(doc_path)
    print('Document loaded:', result.get('chunks'), 'chunks')
else:
    print('Document not found:', doc_path)

# Retrieve chunks
print('\nRetrieving chunks for: "What is TMT Transport Services?"')
chunks = chat.rag.retrieve_relevant_chunks('What is TMT Transport Services?', top_k=5)
print('Retrieved:', len(chunks), 'chunks')

for i, (chunk, score) in enumerate(chunks, 1):
    print(f'\nChunk {i} (Score: {score:.3f}):')
    print(chunk[:200])
