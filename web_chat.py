"""
Web-based Chat Interface for AI Chat System
Runs on localhost:5000 with a simple web UI
"""

import os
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
    print("❌ ERROR: OPENAI_API_KEY is not set!")
    print("="*70)
    print("\nPlease follow these steps:")
    print("1. Get your API key from: https://platform.openai.com/api-keys")
    print("2. Edit the .env file in this folder")
    print("3. Replace the API key with your actual key:")
    print("   OPENAI_API_KEY=sk-your-actual-key-here")
    print("4. Save the file")
    print("5. Restart this server")
    print("="*70 + "\n")
    sys.exit(1)

if 'your-api-key' in api_key.lower() or len(api_key) < 20:
    print("\n" + "="*70)
    print("❌ ERROR: OPENAI_API_KEY appears to be a placeholder!")
    print("="*70)
    print(f"\nCurrent value: {api_key[:30]}...")
    print("\nPlease replace it with a real API key from:")
    print("https://platform.openai.com/account/api-keys")
    print("="*70 + "\n")
    sys.exit(1)

chat = ChatSystem(api_key=api_key)

# Track file uploads
uploaded_documents = []

# Auto-load documents from uploads folder on startup
def load_uploaded_documents():
    """Load all documents from the uploads folder into RAG."""
    uploads_dir = Path('uploads')
    if uploads_dir.exists():
        for file_path in uploads_dir.glob('*'):
            if file_path.is_file() and file_path.suffix in ['.docx', '.pdf', '.txt', '.md', '.csv', '.json']:
                try:
                    print(f"  Loading: {file_path.name}...", end=' ')
                    result = chat.add_document(str(file_path))
                    if result['success']:
                        uploaded_documents.append(file_path.name)
                        print(f"✓ ({result['chunks']} chunks)")
                    else:
                        print(f"✗ Error: {result['error']}")
                except Exception as e:
                    print(f"✗ Failed: {str(e)}")
        
        # Enable RAG if documents are loaded
        if uploaded_documents:
            chat.use_rag = True
            print(f"\n✓ RAG ENABLED - {len(uploaded_documents)} document(s) loaded\n")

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
        use_rag = data.get('use_rag', False)
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Send message to chat system
        result = chat.send_message(user_message, use_rag=use_rag)
        
        if result['success']:
            return jsonify({
                'success': True,
                'response': result['response'],
                'tokens': result['tokens'],
                'api_calls': result['api_call_count']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f"Server error: {str(e)}"
        }), 500


@app.route('/api/documents', methods=['POST'])
def upload_document():
    """Upload a document for RAG."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file
        upload_dir = 'uploads'
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, file.filename)
        file.save(file_path)
        
        # Add to RAG
        result = chat.add_document(file_path)
        
        if result['success']:
            uploaded_documents.append(file.filename)
            return jsonify({
                'success': True,
                'filename': file.filename,
                'chunks': result['chunks'],
                'tokens': result['tokens']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f"Upload error: {str(e)}"
        }), 500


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
        return jsonify({
            'count': len(history),
            'messages': history
        })
    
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
    
    return jsonify({
        'models': models,
        'current': chat.model
    })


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
        return jsonify({
            'success': True,
            'tools': tools,
            'count': len(tools)
        })
    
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
        
        # Extract parameters (everything except 'tool' key)
        params = {k: v for k, v in data.items() if k != 'tool'}
        
        # Execute the tool
        result = chat.execute_freight_tool(tool_name, **params)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  AI CHAT SYSTEM - WEB INTERFACE")
    print("="*60)
    print("\n🚀 Starting server on http://localhost:5000")
    print("\n📖 API Endpoints:")
    print("   POST   /api/chat              - Send a message")
    print("   POST   /api/documents         - Upload a document")
    print("   GET    /api/status            - Get system status")
    print("   GET    /api/history           - Get chat history")
    print("   POST   /api/clear             - Clear history")
    print("   GET    /api/export            - Export conversation")
    print("   GET    /api/models            - List models")
    print("   POST   /api/model             - Change model")
    print("\n🛠️  FREIGHT TOOLS:")
    print("   GET    /api/tools             - List available tools")
    print("   POST   /api/tools/execute     - Execute a freight tool")
    print("\n⚠️  Press CTRL+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='localhost', port=5000)
