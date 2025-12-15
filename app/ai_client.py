"""
AI Client module for communicating with Ollama API.

This module provides a client interface for interacting with Ollama servers,
specifically optimized for the qwen2.5:7b model. It handles system and user
prompt separation, error handling, and response parsing.
"""
import json
import logging
from typing import Dict, Any

import httpx

logger = logging.getLogger("mock_forge_bot")

class AIClient:
    """AI Client for communicating with Ollama API."""
    
    def __init__(self, base_url: str, model: str, timeout: int = 90) -> None:
        """
        Initialize AI Client optimized for qwen2.5:7b model.
        
        Args:
            base_url: Base URL of the Ollama server
            model: Model name to use (e.g., "qwen2.5:7b")
            timeout: Request timeout in seconds (default: 90)
        
        Note:
            Optimized parameters for qwen2.5:7b:
            - Temperature: 0.3 (lower for better JSON accuracy)
            - Top-p: 0.95 (higher for better quality)
            - Top-k: 40 (improves consistency)
            - Repeat penalty: 1.05 (natural responses)
        """
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.timeout = timeout  # Increased for 7B model
    
    def check_connection(self) -> bool:
        """Check if Ollama server is accessible"""
        try:
            # Try to access the API version endpoint
            version_url = f"{self.base_url}/api/version"
            with httpx.Client(timeout=5.0) as client:
                response = client.get(version_url)
                if response.status_code == 200:
                    logger.debug(f"Ollama server is accessible at {self.base_url}")
                    return True
                else:
                    logger.warning(f"Ollama server returned status {response.status_code}")
                    return False
        except httpx.ConnectError:
            logger.error(f"Cannot connect to Ollama server at {self.base_url}. Is it running?")
            return False
        except Exception as e:
            logger.error(f"Error checking Ollama connection: {e}")
            return False
    
    def list_available_models(self) -> list[str]:
        """List available models on the Ollama server"""
        try:
            models_url = f"{self.base_url}/api/tags"
            with httpx.Client(timeout=5.0) as client:
                response = client.get(models_url)
                if response.status_code == 200:
                    data = response.json()
                    models = [model.get("name", "") for model in data.get("models", [])]
                    logger.debug(f"Available models on server: {', '.join(models) if models else 'None'}")
                    return models
                else:
                    logger.warning(f"Failed to list models: status {response.status_code}")
                    return []
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    def generate(
        self, 
        user_prompt: str, 
        system_prompt: str = None
    ) -> Dict[str, Any]:
        """
        Generate AI response with optional system prompt.
        
        Args:
            user_prompt: The user message/prompt
            system_prompt: Optional system prompt for behavior control
        
        Returns:
            Dict containing parsed JSON response
        """
        url = f"{self.base_url}/api/generate"
        
        # Combine system and user prompts if system prompt provided
        # Ollama supports system prompts in the prompt field with special format
        if system_prompt:
            # Format: System prompt followed by user prompt
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
        else:
            full_prompt = user_prompt
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "num_predict": 180,  # Safe buffer for 3 fields (~50-80 tokens typical, 180 = ~540 chars max)
                "temperature": 0.5,   # Higher temperature for more variety in names
                "top_p": 0.9,        # Slightly lower for faster generation
                "top_k": 30,         # Lower top_k for faster generation
                "repeat_penalty": 1.1,  # Higher to discourage repetition
                "seed": -1           # Random seed for variety
            }
        }
        
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
                
                # Better error handling for 404
                if response.status_code == 404:
                    # Try to get more details from the response
                    try:
                        error_data = response.json()
                        error_detail = error_data.get("error", "Unknown error")
                    except (ValueError, KeyError):
                        error_detail = response.text[:200] if response.text else "No error details"
                    
                    # Check available models
                    available_models = self.list_available_models()
                    model_suggestion = ""
                    if available_models:
                        model_suggestion = f"\nAvailable models: {', '.join(available_models[:5])}"
                        if len(available_models) > 5:
                            model_suggestion += f" (and {len(available_models) - 5} more)"
                        if self.model not in available_models:
                            model_suggestion += f"\n⚠️ Model '{self.model}' NOT found in available models!"
                    
                    error_msg = (
                        f"Ollama API endpoint returned 404 (Model not found or endpoint error).\n"
                        f"Server: {self.base_url}\n"
                        f"Requested model: '{self.model}'\n"
                        f"Error details: {error_detail}{model_suggestion}\n\n"
                        f"Please check:\n"
                        f"1. Model '{self.model}' exists on the server (run: ollama list)\n"
                        f"2. If model doesn't exist, pull it: ollama pull {self.model}\n"
                        f"3. Or update AI_MODEL environment variable to an existing model"
                    )
                    logger.error(error_msg)
                    # Try to check connection
                    if not self.check_connection():
                        raise httpx.RequestError(
                            f"Cannot connect to Ollama server. Please verify:\n"
                            f"- Server URL: {self.base_url}\n"
                            f"- Server is running: curl {self.base_url}/api/version\n"
                            f"- Model exists: ollama list | grep {self.model}"
                        )
                    raise httpx.HTTPStatusError(error_msg, request=response.request, response=response)
                
                response.raise_for_status()
                
                # Process response data while still in context
                data = response.json()
                
                # Check if response was truncated (hit token limit)
                if "done" in data and not data.get("done", True):
                    logger.warning("AI response may be incomplete (hit token limit)")
                
                if "response" in data:
                    response_text = data["response"].strip()
                    logger.debug(f"AI Response text (length: {len(response_text)}): {response_text[:200]}...")
                    
                    # Try to extract JSON from response if it contains extra text
                    # Find the first { and last } to extract JSON
                    start_idx = response_text.find('{')
                    if start_idx != -1:
                        # Count braces to find matching closing brace
                        brace_count = 0
                        end_idx = start_idx
                        for i in range(start_idx, len(response_text)):
                            if response_text[i] == '{':
                                brace_count += 1
                            elif response_text[i] == '}':
                                brace_count -= 1
                                if brace_count == 0:
                                    end_idx = i + 1
                                    break
                        
                        # Check if JSON appears incomplete (unmatched braces)
                        if brace_count != 0:
                            logger.warning(f"Incomplete JSON detected (unmatched braces: {brace_count}). Response may be truncated.")
                            return {}  # Return empty to trigger retry
                        
                        if end_idx > start_idx:
                            response_text = response_text[start_idx:end_idx]
                    else:
                        logger.warning("No JSON object found in AI response")
                        return {}
                    
                    try:
                        result = json.loads(response_text)
                        if isinstance(result, dict):
                            return result
                        else:
                            logger.warning(f"AI response is not a dict: {type(result)}")
                    except json.JSONDecodeError as e:
                        logger.error(f"JSON decode error: {e}. Response text: {response_text}")
                        return {}
                else:
                    logger.warning(f"No 'response' field in AI response: {data.keys()}")
        except httpx.ConnectError as e:
            error_msg = (
                f"Cannot connect to Ollama server at {self.base_url}. "
                f"Please check if the server is running and accessible."
            )
            logger.error(error_msg)
            raise httpx.ConnectError(error_msg) from e
        except httpx.TimeoutException as e:
            error_msg = f"Request to Ollama server timed out after {self.timeout}s. The server may be overloaded or the model is too large."
            logger.error(error_msg)
            raise httpx.TimeoutException(error_msg) from e
        except httpx.HTTPStatusError as e:
            logger.error(f"AI request failed with HTTP error: {e}")
            raise
        except httpx.RequestError as e:
            logger.error(f"AI request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in AI client: {e}")
            raise
            
        return {}

