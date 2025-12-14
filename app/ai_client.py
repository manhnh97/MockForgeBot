import httpx
import json
import re
import logging
from typing import Dict, Any

logger = logging.getLogger("mock_forge_bot")

class AIClient:
    def __init__(self, base_url: str, model: str, timeout: int = 90):
        """
        AI Client optimized for 7B models
        - Increased timeout to 90s for larger model processing
        - Optimized parameters for 7B model performance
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
                    logger.info(f"Ollama server is accessible at {self.base_url}")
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
    
    def list_available_models(self) -> list:
        """List available models on the Ollama server"""
        try:
            models_url = f"{self.base_url}/api/tags"
            with httpx.Client(timeout=5.0) as client:
                response = client.get(models_url)
                if response.status_code == 200:
                    data = response.json()
                    models = [model.get("name", "") for model in data.get("models", [])]
                    logger.info(f"Available models on server: {', '.join(models) if models else 'None'}")
                    return models
                else:
                    logger.warning(f"Failed to list models: status {response.status_code}")
                    return []
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    def generate(self, prompt: str) -> Dict[str, Any]:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": 200,  # Reduced from 300 for faster response (still enough for 3 fields JSON)
                "temperature": 0.4,  # Balanced for 7B model - good variation with stability
                "top_p": 0.9,
                "repeat_penalty": 1.1  # Reduce repetition for better quality
            }
        }
        
        logger.debug(f"AI Request URL: {url}")
        logger.debug(f"AI Request payload: {json.dumps(payload, indent=2)}")
        
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
                
                # Better error handling for 404
                if response.status_code == 404:
                    # Try to get more details from the response
                    try:
                        error_data = response.json()
                        error_detail = error_data.get("error", "Unknown error")
                    except:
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
                logger.debug(f"AI Response: {json.dumps(data, indent=2)}")
                
                if "response" in data:
                    response_text = data["response"].strip()
                    logger.debug(f"AI Response text: {response_text}")
                    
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
                        if end_idx > start_idx:
                            response_text = response_text[start_idx:end_idx]
                            logger.debug(f"Extracted JSON: {response_text}")
                    
                    try:
                        result = json.loads(response_text)
                        if isinstance(result, dict):
                            logger.info(f"Successfully parsed AI response: {list(result.keys())}")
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

