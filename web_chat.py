"""
Web-based Chat Interface for AI Chat System
Runs on localhost:5000 with a simple web UI
"""

import os
import re
import sys
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from chat_system import ChatSystem

# Load environment variables from .env file
env_path = Path(__file__).parent / '.env'

# Read .env file directly to ensure we get the latest content
if env_path.exists():
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Also load with dotenv as backup
load_dotenv(dotenv_path=env_path, override=True)

# Initialize Flask app
app = Flask(__name__)

# Initialize chat system - get API key from environment
api_key = os.getenv('OPENAI_API_KEY', '').strip()

if not api_key:
    print("\n" + "="*70)
    print("ERROR: OPENAI_API_KEY is not set!")
    print("="*70)
    sys.exit(1)

if 'your-api-key' in api_key.lower() or len(api_key) < 20:
    print("\n" + "="*70)
    print("ERROR: OPENAI_API_KEY appears to be a placeholder!")
    print("="*70)
    sys.exit(1)

chat = ChatSystem(api_key=api_key)

# Track file uploads
uploaded_documents = []

# Documents to skip during auto-load (irrelevant files).
EXCLUDED_DOCUMENTS = {
    'AI SCHEMA CONTEXT.txt',  # Unrelated facial recognition schema
}

# Temp file prefixes to skip (e.g. Word lock files like ~$filename.docx)
TEMP_FILE_PREFIXES = ('~$', '.~')


def _normalise_stem(stem):
    """Strip trailing ' (N)' duplicate suffixes for deduplication."""
    return re.sub(r'\s*\(\d+\)\s*$', '', stem).strip().lower()


def _sort_key(p):
    """Sort canonical files (no number suffix) before numbered duplicates."""
    has_number = bool(re.search(r'\s*\(\d+\)\s*$', p.stem))
    return (1 if has_number else 0, p.name.lower())


def load_uploaded_documents():
    """Load documents from the uploads folder into RAG.

    - Skips excluded and temp files.
    - Prefers canonical filenames over numbered duplicates (e.g. prefers
      'TMT Transport Services.docx' over 'TMT Transport Services (1).docx').
    - Only loads files that actually exist and are non-empty.
    """
    uploads_dir = Path('uploads')
    if not uploads_dir.exists():
        return

    seen_stems = set()
    supported = {'.docx', '.pdf', '.txt', '.md', '.csv', '.json'}

    for file_path in sorted(uploads_dir.glob('*'), key=_sort_key):
        if not file_path.is_file():
            continue
        if file_path.suffix.lower() not in supported:
            continue

        # Skip temp/lock files
        if any(file_path.name.startswith(prefix) for prefix in TEMP_FILE_PREFIXES):
            print(f"  Skipping (temp file): {file_path.name}")
            continue

        # Skip explicitly excluded files
        if file_path.name in EXCLUDED_DOCUMENTS:
            print(f"  Skipping (excluded): {file_path.name}")
            continue

        # Skip empty files
        if file_path.stat().st_size < 100:
            print(f"  Skipping (too small / empty): {file_path.name}")
            continue

        # Deduplicate by normalised stem
        stem = _normalise_stem(file_path.stem)
        if stem in seen_stems:
            print(f"  Skipping (duplicate): {file_path.name}")
            continue
        seen_stems.add(stem)

        try:
            print(f"  Loading: {file_path.name}...", end=' ')
            result = chat.add_document(str(file_path))
            if result['success']:
                uploaded_documents.append(file_path.name)
                print(f"OK ({result['chunks']} chunks)")
            else:
                print(f"FAILED: {result['error']}")
        except Exception as e:
            print(f"FAILED: {str(e)}")

    if uploaded_documents:
        chat.use_rag = True
        print(f"\nRAG ENABLED - {len(uploaded_documents)} document(s) loaded\n")
    else:
        print("\nNo documents loaded — RAG disabled\n")


# Load documents on startup
print("\nScanning for documents...")
load_uploaded_documents()


@app.route('/')
def index():
    """Serve the main chat interface."""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def send_message():
    """Send a message and get a response."""
    try:
        data = request.json
        user_message = data.get('message', '').strip()

        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400

        # Honour the frontend toggle if explicitly provided; otherwise fall
        # back to the server-side default (True when documents are loaded).
        use_rag = data.get('use_rag', None)

        result = chat.send_message(user_message, use_rag=use_rag)

        if result['success']:
            return jsonify({
                'success': True,
                'response': result['response'],
                'tokens': result['tokens'],
                'api_calls': result['api_call_count']
            })
        else:
            return jsonify({'success': False, 'error': result['error']}), 500

    except Exception as e:
        return jsonify({'success': False, 'error': f"Server error: {str(e)}"}), 500


@app.route('/api/documents', methods=['POST'])
def upload_document():
    """Upload a document for RAG."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        upload_dir = 'uploads'
        os.makedirs(upload_dir, exist_ok=True)

        file_path = os.path.join(upload_dir, file.filename)
        file.save(file_path)

        result = chat.add_document(file_path)

        if result['success']:
            uploaded_documents.append(file.filename)
            chat.use_rag = True
            return jsonify({
                'success': True,
                'filename': file.filename,
                'chunks': result['chunks'],
                'tokens': result['tokens']
            })
        else:
            return jsonify({'success': False, 'error': result['error']}), 400

    except Exception as e:
        return jsonify({'success': False, 'error': f"Upload error: {str(e)}"}), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get system status."""
    try:
        summary = chat.get_conversation_summary()
        efficiency = chat.get_efficiency_report()

        return jsonify({
            'session_id': summary['session_id'],
            'message_count': summary['message_count'],
            'total_api_calls': summary['total_api_calls'],
            'total_tokens': summary['total_tokens_used'],
            'avg_tokens_per_call': efficiency['avg_tokens_per_call'],
            'documents_loaded': summary['documents_loaded'],
            'uploaded_files': uploaded_documents,
            'model': summary['current_model']
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history."""
    try:
        history = chat.conversation_history
        return jsonify({'count': len(history), 'messages': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history."""
    try:
        chat.clear_history()
        uploaded_documents.clear()
        return jsonify({'success': True, 'message': 'History cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export', methods=['GET'])
def export_conversation():
    """Export conversation as JSON."""
    try:
        file_path = chat.export_conversation()
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify({
            'success': True,
            'filename': os.path.basename(file_path),
            'data': data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/models', methods=['GET'])
def get_models():
    """Get available models."""
    models = [
        {'name': 'gpt-4o', 'display': 'GPT-4o (Latest)'},
        {'name': 'gpt-4o-mini', 'display': 'GPT-4o Mini (Fast & Cheap)'},
        {'name': 'gpt-4-turbo', 'display': 'GPT-4 Turbo'},
        {'name': 'gpt-3.5-turbo', 'display': 'GPT-3.5 Turbo (Legacy)'}
    ]
    return jsonify({'models': models, 'current': chat.model})


@app.route('/api/model', methods=['POST'])
def set_model():
    """Change the model."""
    try:
        data = request.json
        model = data.get('model', '').strip()
        if not model:
            return jsonify({'error': 'Model name required'}), 400
        chat.set_model(model)
        return jsonify({'success': True, 'model': chat.model})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tools', methods=['GET'])
def get_tools():
    """Get list of available freight tools."""
    try:
        tools = chat.get_available_tools()
        return jsonify({'success': True, 'tools': tools, 'count': len(tools)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tools/execute', methods=['POST'])
def execute_tool():
    """Execute a freight tool with provided parameters."""
    try:
        data = request.json
        tool_name = data.get('tool', '').strip()
        if not tool_name:
            return jsonify({'error': 'Tool name required'}), 400
        params = {k: v for k, v in data.items() if k != 'tool'}
        result = chat.execute_freight_tool(tool_name, **params)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  AI CHAT SYSTEM - WEB INTERFACE")
    print("="*60)
    print("\nStarting server on http://localhost:5000")
    print("Press CTRL+C to stop\n")
    app.run(debug=True, host='localhost', port=5000)
