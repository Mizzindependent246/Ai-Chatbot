"""
Example Chat Application
Demonstrates the full capabilities of the AI Chat System
"""

import os
from dotenv import load_dotenv
from chat_system import ChatSystem
from config import DEFAULT_MODEL


def print_separator(char="=", length=60):
    """Print a separator line."""
    print(char * length)


def main():
    """Main chat application."""
    # Load environment variables
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable not set!")
        print("Please set your API key in the .env file or environment variables.")
        return
    
    print("\n" + "="*60)
    print("   AI CHAT SYSTEM WITH RAG".center(60))
    print("="*60)
    
    # Initialize chat system
    chat = ChatSystem(api_key=api_key)
    print(f"\n✓ Chat System initialized")
    print(f"✓ Model: {DEFAULT_MODEL}")
    print(f"✓ Session ID: {chat.session_id}")
    
    print("\n" + "-"*60)
    print("AVAILABLE COMMANDS:")
    print("-"*60)
    print("  /quit          - Exit the chat")
    print("  /models        - Show available models")
    print("  /history       - Show conversation history")
    print("  /status        - Show RAG and efficiency status")
    print("  /clear         - Clear conversation history")
    print("  /save          - Save conversation to file")
    print("  /load <path>   - Load previously saved conversation")
    print("  /addfile <path>- Add document to RAG pipeline")
    print("  /rag on/off    - Enable/disable RAG")
    print("  /model <name>  - Switch to different model")
    print("-"*60 + "\n")
    
    rag_enabled = False
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower().startswith('/'):
                handle_command(user_input, chat)
                continue
            
            # Send message to chat system
            print("\n🔄 Processing...")
            result = chat.send_message(user_input, use_rag=rag_enabled)
            
            if result['success']:
                print("\n" + "-"*60)
                print(f"\nAssistant: {result['response']}\n")
                
                # Show token usage
                tokens = result['tokens']
                print("-"*60)
                print(f"📊 Token Usage:")
                print(f"  • Input: {tokens['input']}")
                print(f"  • Output: {tokens['output']}")
                print(f"  • Total: {tokens['total']}")
                if tokens['rag_context'] > 0:
                    print(f"  • RAG Context: {tokens['rag_context']}")
                print(f"  • API Calls: {result['api_call_count']}")
            else:
                print(f"\n❌ Error: {result['error']}\n")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Chat interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {str(e)}\n")


def handle_command(command: str, chat: ChatSystem) -> None:
    """
    Handle special commands.
    
    Args:
        command: The command string
        chat: ChatSystem instance
    """
    parts = command[1:].split(maxsplit=1)
    cmd = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""
    
    if cmd == "quit":
        print("\n" + "="*60)
        summary = chat.get_conversation_summary()
        print("CONVERSATION SUMMARY")
        print("="*60)
        print(f"Messages: {summary['message_count']}")
        print(f"API Calls: {summary['total_api_calls']}")
        print(f"Total Tokens: {summary['total_tokens_used']}")
        print(f"Documents Loaded: {summary['documents_loaded']}")
        print("="*60)
        print("Goodbye! 👋\n")
        exit()
    
    elif cmd == "models":
        print("\n" + "-"*60)
        print("AVAILABLE MODELS:")
        print("-"*60)
        models = [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-3.5-turbo"
        ]
        for i, model in enumerate(models, 1):
            marker = " ← Current" if model == chat.model else ""
            print(f"  {i}. {model}{marker}")
        print("-"*60)
        print("Use: /model <model_name> to change")
    
    elif cmd == "model":
        if arg:
            chat.set_model(arg)
            print(f"\n✓ Model changed to: {arg}")
        else:
            print(f"\n⚠️  Current model: {chat.model}")
    
    elif cmd == "history":
        print_separator("=", 60)
        print("CONVERSATION HISTORY")
        print_separator("=", 60)
        if not chat.conversation_history:
            print("No messages yet.")
        else:
            for i, entry in enumerate(chat.conversation_history, 1):
                print(f"\n[{i}] {entry['timestamp']}")
                print(f"  Q: {entry['user_input'][:80]}...")
                print(f"  A: {entry['response'][:80]}...")
                print(f"  Tokens: {entry['tokens']['total']}")
        print_separator("=", 60)
    
    elif cmd == "status":
        print_separator("=", 60)
        print("SYSTEM STATUS")
        print_separator("=", 60)
        summary = chat.get_conversation_summary()
        print(f"Session: {summary['session_id']}")
        print(f"Model: {summary['current_model']}")
        print(f"Messages: {summary['message_count']}")
        print(f"Total Tokens: {summary['total_tokens_used']}")
        print(f"API Calls: {summary['total_api_calls']}")
        
        rag = summary['rag_status']
        print(f"\n📚 RAG Status:")
        print(f"  • Documents: {rag['documents_loaded']}")
        print(f"  • Total Chunks: {rag['total_chunks']}")
        print(f"  • Document Tokens: {rag['total_doc_tokens']}")
        
        print("\n📊 Efficiency Report:")
        efficiency = chat.get_efficiency_report()
        print(f"  • Avg Tokens/Call: {efficiency['avg_tokens_per_call']:.1f}")
        print(f"  • RAG Context Tokens: {efficiency['rag_context_tokens_total']}")
        print_separator("=", 60)
    
    elif cmd == "clear":
        chat.clear_history()
        print("\n✓ Conversation history cleared")
    
    elif cmd == "save":
        path = chat.export_conversation(arg if arg else None)
        print(f"\n✓ Conversation saved to: {path}")
    
    elif cmd == "load":
        if not arg:
            print("\n⚠️  Please provide a file path: /load <path>")
        elif chat.load_conversation(arg):
            print(f"\n✓ Conversation loaded from: {arg}")
        else:
            print(f"\n❌ Failed to load conversation")
    
    elif cmd == "addfile":
        if not arg:
            print("\n⚠️  Please provide a file path: /addfile <path>")
        else:
            result = chat.add_document(arg)
            if result['success']:
                print(f"\n✓ Document added: {result['file']}")
                print(f"  • Chunks: {result['chunks']}")
                print(f"  • Tokens: {result['tokens']}")
            else:
                print(f"\n❌ Error: {result['error']}")
    
    elif cmd == "rag":
        if arg.lower() == "on":
            chat.use_rag = True
            print("\n✓ RAG enabled")
        elif arg.lower() == "off":
            chat.use_rag = False
            print("\n✓ RAG disabled")
        else:
            status = "enabled" if chat.use_rag else "disabled"
            print(f"\n⚠️  RAG is currently {status}")
    
    else:
        print(f"\n⚠️  Unknown command: /{cmd}")
        print("Type /quit to see all available commands")


if __name__ == "__main__":
    main()
