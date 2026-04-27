"""
Main AI Chat System with History, RAG, and Efficiency Optimization
"""

import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from openai import OpenAI, OpenAIError
from rag_engine import RAGEngine
from utils import estimate_tokens
from freight_tools import FreightTools
from config import (
    DEFAULT_MODEL, DEFAULT_SYSTEM_MESSAGE, MAX_CHAT_HISTORY_TOKENS,
    TOKEN_BUFFER, CONTEXT_WINDOW_LIMIT, CACHE_ENABLED
)


class ChatSystem:
    """
    Efficient AI chat system with conversation history, RAG, and file attachment support.
    """
    
    def __init__(self, api_key: Optional[str] = None, system_message: str = DEFAULT_SYSTEM_MESSAGE):
        """
        Initialize the chat system.
        
        Args:
            api_key: OpenAI API key (if None, will use environment variable)
            system_message: System prompt for the assistant
        """
        self.client = OpenAI(api_key=api_key)
        self.system_message = system_message
        self.model = DEFAULT_MODEL
        
        # Chat history management
        self.messages: List[Dict] = []
        self.conversation_history: List[Dict] = []  # Full history with metadata
        
        # RAG engine
        self.rag = RAGEngine()
        
        # Efficiency tracking
        self.api_call_count = 0
        self.total_tokens_used = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.use_rag = False
        
        # Session metadata
        self.session_start = datetime.now()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def set_model(self, model: str) -> None:
        """Set the model to use for chat completions."""
        self.model = model
    
    def set_system_message(self, message: str) -> None:
        """Update the system message/prompt."""
        self.system_message = message
        # Rebuild messages with new system message
        self._rebuild_messages()
    
    def execute_freight_tool(self, tool_name: str, **kwargs) -> Dict:
        """
        Execute a freight/logistics tool.
        
        Args:
            tool_name: Name of the tool to execute
            **kwargs: Tool-specific parameters
            
        Returns:
            Tool execution result
            
        Example:
            >>> chat.execute_freight_tool('calculate_freight_rate', weight_kg=500, distance_km=150, service_type='express')
        """
        try:
            if tool_name == 'calculate_freight_rate':
                return FreightTools.calculate_freight_rate(
                    kwargs.get('weight_kg', 0),
                    kwargs.get('distance_km', 0),
                    kwargs.get('service_type', 'standard')
                )
            
            elif tool_name == 'estimate_delivery_time':
                return FreightTools.estimate_delivery_time(
                    kwargs.get('distance_km', 0),
                    kwargs.get('service_type', 'standard')
                )
            
            elif tool_name == 'validate_address':
                return FreightTools.validate_address(kwargs.get('address', ''))
            
            elif tool_name == 'convert_weight':
                return FreightTools.convert_weight(
                    kwargs.get('amount', 0),
                    kwargs.get('from_unit', 'kg'),
                    kwargs.get('to_unit', 'kg')
                )
            
            elif tool_name == 'generate_freight_quote':
                return FreightTools.generate_freight_quote(
                    kwargs.get('weight_kg', 0),
                    kwargs.get('distance_km', 0),
                    kwargs.get('service_type', 'standard'),
                    kwargs.get('origin', 'Origin'),
                    kwargs.get('destination', 'Destination')
                )
            
            else:
                return {'success': False, 'error': f'Unknown tool: {tool_name}'}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_available_tools(self) -> List[Dict]:
        """Get list of all available freight tools."""
        from freight_tools import get_freight_tools_list
        return get_freight_tools_list()
    
    def add_document(self, file_path: str) -> Dict:
        """
        Add a document to the RAG engine.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Result of document loading
        """
        result = self.rag.add_document(file_path)
        if result['success']:
            self.use_rag = True
        return result
    
    def send_message(self, user_input: str, use_rag: Optional[bool] = None) -> Dict:
        """
        Send a message and get a response from the AI.
        
        Args:
            user_input: The user's message
            use_rag: Whether to use RAG (None = use default)
            
        Returns:
            Dictionary with response and metadata
        """
        rag_context_tokens = 0
        augmented_input = user_input
        
        # Prepend current date to ensure model uses current year for calculations
        current_date = datetime.now().strftime('%B %d, %Y')
        current_year = datetime.now().year
        augmented_input = f"[Current date: {current_date} | Current year: {current_year}]\n{augmented_input}"
        
        # Apply RAG if enabled
        if use_rag is None:
            use_rag = self.use_rag
        
        if use_rag and self.rag.documents:
            augmented_input, rag_context_tokens = self.rag.augment_prompt_with_context(augmented_input)
        
        # Add user message to history
        user_message = {
            "role": "user",
            "content": augmented_input
        }
        self.messages.append(user_message)
        
        # Check if we need to trim history to avoid token limits
        self._manage_conversation_history()
        
        try:
            # Make API call
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                temperature=0.7,
                max_tokens=2000
            )
            
            # Extract response
            assistant_message = response.choices[0].message.content
            
            # Track token usage
            self.api_call_count += 1
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            self.total_tokens_used += total_tokens
            
            # Add assistant response to history
            assistant_msg = {
                "role": "assistant",
                "content": assistant_message
            }
            self.messages.append(assistant_msg)
            
            # Store in conversation history with metadata
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'user_input': user_input,
                'augmented_input': augmented_input if use_rag else None,
                'response': assistant_message,
                'model': self.model,
                'tokens': {
                    'input': input_tokens,
                    'output': output_tokens,
                    'total': total_tokens,
                    'rag_context': rag_context_tokens
                }
            })
            
            return {
                'success': True,
                'response': assistant_message,
                'tokens': {
                    'input': input_tokens,
                    'output': output_tokens,
                    'total': total_tokens,
                    'rag_context': rag_context_tokens
                },
                'model': self.model,
                'api_call_count': self.api_call_count
            }
        
        except OpenAIError as e:
            return {
                'success': False,
                'error': str(e),
                'api_call_count': self.api_call_count
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}",
                'api_call_count': self.api_call_count
            }
    
    def _manage_conversation_history(self) -> None:
        """
        Manage conversation history to stay within token limits.
        Keeps recent messages and removes oldest ones if needed.
        """
        current_tokens = estimate_tokens(self._format_messages_for_tokencount())
        max_history_tokens = MAX_CHAT_HISTORY_TOKENS
        
        # If under limit, nothing to do
        if current_tokens <= max_history_tokens:
            return
        
        # Remove oldest user/assistant pairs while keeping system message
        while len(self.messages) > 1 and current_tokens > max_history_tokens:
            # Always keep system message, remove oldest pair
            if len(self.messages) > 1:
                self.messages.pop(1)  # Remove first non-system message
                current_tokens = estimate_tokens(self._format_messages_for_tokencount())
    
    def _format_messages_for_tokencount(self) -> str:
        """Format messages as string for token counting."""
        result = self.system_message
        for msg in self.messages:
            result += f"\n{msg['role']}: {msg['content']}"
        return result
    
    def _rebuild_messages(self) -> None:
        """Rebuild messages list with new system message."""
        # For efficiency, reconstruct messages
        old_messages = self.messages[:]
        self.messages = []
        # System message is added implicitly in API calls
        self.messages = old_messages
    
    def get_conversation_summary(self) -> Dict:
        """
        Get a summary of the current conversation.
        
        Returns:
            Dictionary with conversation statistics
        """
        return {
            'session_id': self.session_id,
            'session_start': self.session_start.isoformat(),
            'message_count': len(self.conversation_history),
            'total_api_calls': self.api_call_count,
            'total_tokens_used': self.total_tokens_used,
            'average_tokens_per_call': self.total_tokens_used / self.api_call_count if self.api_call_count > 0 else 0,
            'documents_loaded': len(self.rag.documents),
            'rag_status': self.rag.get_status(),
            'current_model': self.model
        }
    
    def clear_history(self) -> None:
        """Clear conversation history (keeps system message)."""
        self.messages.clear()
        self.conversation_history.clear()
        self.api_call_count = 0
        self.total_tokens_used = 0
        self.cache_hits = 0
        self.cache_misses = 0
    
    def export_conversation(self, file_path: Optional[str] = None) -> str:
        """
        Export the conversation history to a JSON file.
        
        Args:
            file_path: Path to save the conversation (if None, uses default)
            
        Returns:
            Path to the exported file
        """
        if not file_path:
            file_path = f"conversation_{self.session_id}.json"
        
        export_data = {
            'session_info': self.get_conversation_summary(),
            'conversation': self.conversation_history
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return file_path
    
    def load_conversation(self, file_path: str) -> bool:
        """
        Load a previously exported conversation.
        
        Args:
            file_path: Path to the conversation file
            
        Returns:
            Whether loading was successful
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.conversation_history = data.get('conversation', [])
                # Reconstruct messages from history
                self.messages.clear()
                for entry in self.conversation_history:
                    self.messages.append({
                        "role": "user",
                        "content": entry['user_input']
                    })
                    self.messages.append({
                        "role": "assistant",
                        "content": entry['response']
                    })
                return True
        except Exception as e:
            print(f"Error loading conversation: {str(e)}")
            return False
    
    def get_efficiency_report(self) -> Dict:
        """
        Get a report on efficiency metrics.
        
        Returns:
            Dictionary with efficiency statistics
        """
        return {
            'api_calls': self.api_call_count,
            'total_tokens': self.total_tokens_used,
            'avg_tokens_per_call': self.total_tokens_used / self.api_call_count if self.api_call_count > 0 else 0,
            'messages_in_history': len(self.conversation_history),
            'documents_loaded': len(self.rag.documents),
            'rag_context_tokens_total': sum(
                entry.get('tokens', {}).get('rag_context', 0) 
                for entry in self.conversation_history
            ),
            'session_duration': (datetime.now() - self.session_start).total_seconds(),
            'model': self.model
        }
