"""Ollama LLM Provider - Local open-source LLM inference.

Ollama runs open-source models locally on your machine.
Download from https://ollama.ai
Popular models: llama2, mistral, neural-chat, openchat
"""

import logging
import time
import json
from typing import Optional
import httpx
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class OllamaProvider:
    """Ollama LLM Provider for local script generation."""
    
    def __init__(self, api_url: str = "http://localhost:11434", model: str = "mistral"):
        """
        Initialize Ollama provider.
        
        Args:
            api_url: Ollama API endpoint (default: http://localhost:11434)
            model: Model name (llama2, mistral, neural-chat, openchat, etc.)
        """
        self.api_url = api_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=120.0)  # Longer timeout for local inference
        self.model_name = model
    
    async def _check_ollama_running(self) -> bool:
        """Check if Ollama is running."""
        try:
            response = await self.client.get(f"{self.api_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    async def generate_script(
        self, 
        topic: str, 
        style: str = "Informative"
    ) -> dict:
        """
        Generate script using Ollama API.
        
        Args:
            topic: Video topic
            style: Script style (Informative, Funny, Inspirational, etc.)
        
        Returns:
            Dictionary with script content, metadata, and execution time
        """
        
        # Check if Ollama is running
        is_running = await self._check_ollama_running()
        if not is_running:
            raise RuntimeError(
                f"Ollama is not running at {self.api_url}. "
                "Please start Ollama and ensure the API is accessible."
            )
        
        prompt = f"""Generate a compelling {style.lower()} video script about: {topic}

Requirements:
- Length: 30-45 seconds of speaking time (approximately 75-110 words)
- Tone: {style}
- Format: Natural, conversational language
- Include: Hook, main message, call-to-action
- Avoid: Jargon, overly technical terms
- Be engaging and memorable

Provide ONLY the script text, nothing else. No explanations, no metadata, no markdown."""

        try:
            start_time = time.time()
            
            response = await self.client.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.7,
                }
            )
            
            execution_time = time.time() - start_time
            
            if response.status_code != 200:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                raise RuntimeError(f"Ollama API error: {response.text}")
            
            data = response.json()
            
            # Extract script content
            script_content = data["response"].strip()
            
            # Ollama doesn't provide token usage by default
            # We estimate based on rough conversion (1 token ≈ 4 characters)
            token_usage = {
                "prompt_tokens": len(prompt) // 4,
                "completion_tokens": len(script_content) // 4,
                "total_tokens": (len(prompt) + len(script_content)) // 4,
            }
            
            logger.info(f"Ollama script generated in {execution_time:.2f}s using {self.model}")
            
            return {
                "content": script_content,
                "token_usage": token_usage,
                "execution_time": execution_time,
                "model": self.model,
                "provider": "Ollama",
            }
        
        except httpx.RequestError as e:
            logger.error(f"Ollama request error: {str(e)}")
            raise RuntimeError(f"Could not connect to Ollama at {self.api_url}. {str(e)}")
        except (KeyError, json.JSONDecodeError) as e:
            logger.error(f"Error parsing Ollama response: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Ollama generation: {str(e)}")
            raise

    async def generate_script_and_keywords(
        self, 
        topic: str, 
        style: str = "Informative"
    ) -> dict:
        """
        Generate both script and keywords using Ollama API in a single call.
        
        Args:
            topic: Video topic
            style: Script style (Informative, Funny, Inspirational, etc.)
        
        Returns:
            Dictionary with script content, keywords, metadata, and execution time
        """
        
        # Check if Ollama is running
        is_running = await self._check_ollama_running()
        if not is_running:
            raise RuntimeError(
                f"Ollama is not running at {self.api_url}. "
                "Please start Ollama and ensure the API is accessible."
            )
        
        prompt = f"""Generate a compelling {style.lower()} video script about: {topic}

Requirements:
- Length: 30-45 seconds of speaking time (approximately 75-110 words)
- Tone: {style}
- Format: Natural, conversational language
- Include: Hook, main message, call-to-action
- Avoid: Jargon, overly technical terms
- Be engaging and memorable

Also provide 5-7 search keywords for finding relevant stock footage.

Provide your response in this exact JSON format:
{{
    "script": "Your script text here",
    "search_keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"]
}}

Provide ONLY the JSON, nothing else. No explanations, no markdown."""

        try:
            start_time = time.time()
            
            response = await self.client.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.7,
                    "format": "json",
                }
            )
            
            execution_time = time.time() - start_time
            
            if response.status_code != 200:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                raise RuntimeError(f"Ollama API error: {response.text}")
            
            data = response.json()
            
            # Extract JSON content
            content = data["response"].strip()
            parsed_content = json.loads(content)
            
            # Ollama doesn't provide token usage by default
            # We estimate based on rough conversion (1 token ≈ 4 characters)
            token_usage = {
                "prompt_tokens": len(prompt) // 4,
                "completion_tokens": len(content) // 4,
                "total_tokens": (len(prompt) + len(content)) // 4,
            }
            
            logger.info(f"Ollama script and keywords generated in {execution_time:.2f}s using {self.model}")
            
            return {
                "script": parsed_content["script"],
                "search_keywords": parsed_content["search_keywords"],
                "token_usage": token_usage,
                "execution_time": execution_time,
                "model": self.model,
                "provider": "Ollama",
            }
        
        except httpx.RequestError as e:
            logger.error(f"Ollama request error: {str(e)}")
            raise RuntimeError(f"Could not connect to Ollama at {self.api_url}. {str(e)}")
        except (KeyError, json.JSONDecodeError) as e:
            logger.error(f"Error parsing Ollama response: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Ollama generation: {str(e)}")
            raise
