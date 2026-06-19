"""Groq LLM Provider - Fast open-source LLM inference.

Groq offers fast API access to open-source models like Mixtral-8x7b.
Free tier available at https://console.groq.com
"""

import logging
import time
import json
from typing import Optional
import httpx
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class GroqProvider:
    """Groq LLM Provider for fast script generation."""
    
    def __init__(self, api_key: str, model: str = "mixtral-8x7b-32768"):
        """
        Initialize Groq provider.
        
        Args:
            api_key: Groq API key from https://console.groq.com
            model: Model ID (default: mixtral-8x7b-32768)
        """
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.client = httpx.AsyncClient(timeout=60.0)
        self.model_name = model
    
    async def generate_script(
        self, 
        topic: str, 
        style: str = "Informative"
    ) -> dict:
        """
        Generate script using Groq API.
        
        Args:
            topic: Video topic
            style: Script style (Informative, Funny, Inspirational, etc.)
        
        Returns:
            Dictionary with script content, metadata, and token usage
        """
        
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
                self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are an expert video script writer who creates engaging content for social media reels. You write clear, concise, and compelling scripts that hook viewers immediately."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 300,
                }
            )
            
            execution_time = time.time() - start_time
            
            if response.status_code != 200:
                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                raise RuntimeError(f"Groq API error: {response.text}")
            
            data = response.json()
            
            # Extract script content
            script_content = data["choices"][0]["message"]["content"].strip()
            
            # Extract token usage
            token_usage = {
                "prompt_tokens": data["usage"]["prompt_tokens"],
                "completion_tokens": data["usage"]["completion_tokens"],
                "total_tokens": data["usage"]["total_tokens"],
            }
            
            logger.info(f"Groq script generated in {execution_time:.2f}s")
            
            return {
                "content": script_content,
                "token_usage": token_usage,
                "execution_time": execution_time,
                "model": self.model,
                "provider": "Groq",
            }
        
        except httpx.RequestError as e:
            logger.error(f"Groq request error: {str(e)}")
            raise
        except (KeyError, json.JSONDecodeError) as e:
            logger.error(f"Error parsing Groq response: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Groq generation: {str(e)}")
            raise

    async def generate_script_and_keywords(
        self, 
        topic: str, 
        style: str = "Informative"
    ) -> dict:
        """
        Generate both script and keywords using Groq API in a single call.
        
        Args:
            topic: Video topic
            style: Script style (Informative, Funny, Inspirational, etc.)
        
        Returns:
            Dictionary with script content, keywords, metadata, and token usage
        """
        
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
                self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are an expert video script writer who creates engaging content for social media reels. You also excel at selecting relevant keywords for stock footage."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500,
                    "response_format": {"type": "json_object"}
                }
            )
            
            execution_time = time.time() - start_time
            
            if response.status_code != 200:
                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                raise RuntimeError(f"Groq API error: {response.text}")
            
            data = response.json()
            
            # Extract JSON content
            content = data["choices"][0]["message"]["content"].strip()
            parsed_content = json.loads(content)
            
            # Extract token usage
            token_usage = {
                "prompt_tokens": data["usage"]["prompt_tokens"],
                "completion_tokens": data["usage"]["completion_tokens"],
                "total_tokens": data["usage"]["total_tokens"],
            }
            
            logger.info(f"Groq script and keywords generated in {execution_time:.2f}s")
            
            return {
                "script": parsed_content["script"],
                "search_keywords": parsed_content["search_keywords"],
                "token_usage": token_usage,
                "execution_time": execution_time,
                "model": self.model,
                "provider": "Groq",
            }
        
        except httpx.RequestError as e:
            logger.error(f"Groq request error: {str(e)}")
            raise
        except (KeyError, json.JSONDecodeError) as e:
            logger.error(f"Error parsing Groq response: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Groq generation: {str(e)}")
            raise
