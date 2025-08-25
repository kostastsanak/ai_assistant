"""
AI Model integration for the Voice Assistant.
Handles communication with Ollama AI for generating responses.
"""

import requests
import json
import threading
import queue
import time
from typing import Optional, Dict, Any
from logger import log_info, log_error, log_debug, log_warning
from config import (
    OLLAMA_BASE_URL, OLLAMA_MODEL, AI_TEMPERATURE, AI_TOP_P, 
    AI_MAX_TOKENS, AI_TIMEOUT
)


class OllamaAI:
    """
    Ollama AI model interface with robust error handling.
    
    Handles connection, model validation, and response generation
    with configurable parameters and timeout management.
    """
    
    def __init__(self, model_name: str = OLLAMA_MODEL, base_url: str = OLLAMA_BASE_URL):
        """
        Initialize Ollama AI client.
        
        Args:
            model_name: Name of the Ollama model to use
            base_url: Base URL for Ollama API
        """
        self.model_name = model_name
        self.base_url = base_url
        self.server_url = base_url.replace('/api', '')
        
        # AI generation parameters
        self.temperature = AI_TEMPERATURE
        self.top_p = AI_TOP_P
        self.max_tokens = AI_MAX_TOKENS
        self.timeout = AI_TIMEOUT
        
        log_info(f"OllamaAI initialized - model: {model_name}, url: {base_url}")
    
    def test_connection(self) -> bool:
        """
        Test connection to Ollama server.
        
        Returns:
            True if server is accessible, False otherwise
        """
        try:
            log_debug(f"Testing connection to {self.server_url}")
            response = requests.get(f"{self.server_url}/api/tags", timeout=5)
            
            if response.status_code == 200:
                models = response.json().get('models', [])
                available_models = [model.get('name', 'unknown') for model in models]
                log_info(f"Connected to Ollama - available models: {available_models}")
                
                # Check if our model is available
                model_available = any(self.model_name in model for model in available_models)
                if model_available:
                    log_info(f"Model {self.model_name} is available")
                else:
                    log_warning(f"Model {self.model_name} not found in available models")
                
                return True
            else:
                log_error(f"Ollama server returned status {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            log_error(f"Connection error: {e}")
            return False
        except Exception as e:
            log_error(f"Unexpected error testing connection: {e}")
            return False
    
    def generate_response(self, user_input: str, timeout: Optional[int] = None) -> str:
        """
        Generate AI response using threaded execution with timeout.
        
        Args:
            user_input: User's input text
            timeout: Optional timeout override
            
        Returns:
            AI response text, or error message if failed
        """
        if not user_input.strip():
            log_warning("Empty user input provided")
            return "I didn't hear anything. Could you please say that again?"
        
        timeout = timeout or self.timeout
        result_queue = queue.Queue()
        
        def ai_worker():
            """Worker function for AI generation."""
            try:
                log_debug(f"Generating response for: '{user_input[:50]}...'")
                print("🤔 AI is thinking...")
                
                response_text = self._make_generation_request(user_input, timeout)
                result_queue.put(response_text)
                
            except Exception as e:
                log_error(f"AI worker error: {e}")
                result_queue.put("I'm experiencing some technical difficulties right now.")
        
        # Start AI generation in separate thread
        ai_thread = threading.Thread(target=ai_worker, daemon=True)
        ai_thread.start()
        
        try:
            # Wait for result with timeout
            response = result_queue.get(timeout=timeout)
            log_info(f"Generated response: '{response[:100]}...'")
            return response
            
        except queue.Empty:
            log_error(f"AI generation timeout ({timeout}s)")
            return "Sorry, I took too long to think of a response. Could you try again?"
    
    def _make_generation_request(self, user_input: str, timeout: int) -> str:
        """
        Make the actual API request to Ollama.
        
        Args:
            user_input: User's input text
            timeout: Request timeout
            
        Returns:
            Generated response text
        """
        payload = {
            "model": self.model_name,
            "prompt": f"Human: {user_input}\nAssistant:",
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "top_p": self.top_p,
                "num_predict": self.max_tokens
            }
        }
        
        log_debug(f"Making API request with payload: {json.dumps(payload, indent=2)}")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/generate",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=timeout
            )
            
            request_time = time.time() - start_time
            log_debug(f"API request completed in {request_time:.2f}s")
            
            if response.status_code == 200:
                response_data = response.json()
                ai_response = response_data.get("response", "").strip()
                
                if ai_response:
                    # Log response metadata if available
                    if "eval_count" in response_data:
                        eval_count = response_data["eval_count"]
                        eval_duration = response_data.get("eval_duration", 0) / 1e9  # Convert to seconds
                        tokens_per_second = eval_count / eval_duration if eval_duration > 0 else 0
                        log_debug(f"Response stats - tokens: {eval_count}, speed: {tokens_per_second:.1f} tok/s")
                    
                    return ai_response
                else:
                    log_warning("Received empty response from AI")
                    return "I'm not sure how to respond to that. Could you try rephrasing?"
            
            elif response.status_code == 404:
                log_error(f"Model {self.model_name} not found")
                return f"The AI model '{self.model_name}' is not available. Please check your configuration."
            
            else:
                log_error(f"API request failed with status {response.status_code}: {response.text}")
                return "Sorry, I'm having trouble connecting to my AI brain right now."
                
        except requests.exceptions.Timeout:
            log_error(f"API request timeout ({timeout}s)")
            return "I'm thinking too slowly today. Could you try again?"
            
        except requests.exceptions.ConnectionError:
            log_error("Connection error to Ollama server")
            return "I can't connect to my AI brain. Is the Ollama server running?"
            
        except requests.exceptions.RequestException as e:
            log_error(f"Request error: {e}")
            return "I'm having network troubles. Please try again in a moment."
            
        except json.JSONDecodeError as e:
            log_error(f"JSON decode error: {e}")
            return "I received a garbled response. Please try again."
            
        except Exception as e:
            log_error(f"Unexpected error in API request: {e}")
            return "Something unexpected happened in my thinking process."
    
    def update_parameters(self, 
                         temperature: Optional[float] = None,
                         top_p: Optional[float] = None, 
                         max_tokens: Optional[int] = None) -> None:
        """
        Update AI generation parameters.
        
        Args:
            temperature: Randomness (0.0-1.0, higher = more creative)
            top_p: Nucleus sampling parameter (0.0-1.0)
            max_tokens: Maximum tokens to generate
        """
        if temperature is not None:
            self.temperature = max(0.0, min(1.0, temperature))
            log_info(f"Temperature updated to: {self.temperature}")
        
        if top_p is not None:
            self.top_p = max(0.0, min(1.0, top_p))
            log_info(f"Top-p updated to: {self.top_p}")
        
        if max_tokens is not None:
            self.max_tokens = max(1, max_tokens)
            log_info(f"Max tokens updated to: {self.max_tokens}")
    
    def get_model_info(self) -> Optional[Dict[str, Any]]:
        """
        Get information about the current model.
        
        Returns:
            Model info dict or None if failed
        """
        try:
            response = requests.post(
                f"{self.base_url}/show",
                json={"name": self.model_name},
                timeout=5
            )
            
            if response.status_code == 200:
                model_info = response.json()
                log_debug(f"Retrieved model info: {model_info.get('details', {})}")
                return model_info
            
        except Exception as e:
            log_error(f"Error getting model info: {e}")
        
        return None
    
    def test_generation(self) -> bool:
        """
        Test AI generation with a simple prompt.
        
        Returns:
            True if test successful, False otherwise
        """
        try:
            test_prompt = "Say 'AI is working correctly!' and nothing else."
            log_info("Running AI generation test")
            
            response = self.generate_response(test_prompt, timeout=10)
            
            if response and "working correctly" in response.lower():
                log_info("AI generation test passed")
                return True
            else:
                log_warning(f"AI generation test failed - response: {response}")
                return False
                
        except Exception as e:
            log_error(f"AI generation test error: {e}")
            return False


class ConversationManager:
    """
    Manages conversation state and context for the AI.
    
    Handles conversation history, context management, and
    response post-processing.
    """
    
    def __init__(self, ai_model: OllamaAI, max_history: int = 10):
        """
        Initialize conversation manager.
        
        Args:
            ai_model: OllamaAI instance to use
            max_history: Maximum conversation history to maintain
        """
        self.ai_model = ai_model
        self.max_history = max_history
        self.conversation_history = []
        self.conversation_count = 0
        
        log_info(f"ConversationManager initialized with max_history: {max_history}")
    
    def add_exchange(self, user_input: str, ai_response: str) -> None:
        """
        Add a conversation exchange to history.
        
        Args:
            user_input: User's input
            ai_response: AI's response
        """
        self.conversation_history.append({
            'user': user_input,
            'assistant': ai_response,
            'timestamp': time.time()
        })
        
        # Maintain history size
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
        
        log_debug(f"Added exchange to history (total: {len(self.conversation_history)})")
    
    def generate_contextual_response(self, user_input: str) -> str:
        """
        Generate AI response with conversation context.
        
        Args:
            user_input: User's current input
            
        Returns:
            AI response text
        """
        self.conversation_count += 1
        
        # For now, use simple generation without context
        # TODO: Implement context-aware generation
        response = self.ai_model.generate_response(user_input)
        
        # Add to history
        self.add_exchange(user_input, response)
        
        return response
    
    def get_conversation_stats(self) -> Dict[str, Any]:
        """
        Get conversation statistics.
        
        Returns:
            Dictionary with conversation stats
        """
        return {
            'total_exchanges': len(self.conversation_history),
            'conversation_count': self.conversation_count,
            'max_history': self.max_history,
            'last_exchange_time': self.conversation_history[-1]['timestamp'] if self.conversation_history else None
        }


# Global AI instances
ai_model = OllamaAI()
conversation_manager = ConversationManager(ai_model)

# Convenience functions
def initialize_ai() -> bool:
    """
    Initialize and test AI connection.
    
    Returns:
        True if successful, False otherwise
    """
    if not ai_model.test_connection():
        print("❌ Ollama not running! Start with: 'ollama serve'")
        return False
    
    print(f"✅ Connected to Ollama model: {ai_model.model_name}")
    return True

def generate_ai_response(user_input: str) -> str:
    """
    Generate AI response using global conversation manager.
    
    Args:
        user_input: User's input text
        
    Returns:
        AI response text
    """
    return conversation_manager.generate_contextual_response(user_input)

def update_ai_settings(temperature: Optional[float] = None, 
                      top_p: Optional[float] = None,
                      max_tokens: Optional[int] = None) -> None:
    """
    Update AI generation parameters.
    
    Args:
        temperature: Creativity level (0.0-1.0)
        top_p: Nucleus sampling parameter
        max_tokens: Maximum response length
    """
    ai_model.update_parameters(temperature, top_p, max_tokens)