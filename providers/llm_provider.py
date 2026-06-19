import logging
from abc import ABC, abstractmethod
from typing import Type
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from pydantic import BaseModel
import json

from config.settings import ApiKeySettings
from .llm_models import Script, Keywords, Caption, Hashtags, Metadata, ScriptAndKeywords

logger = logging.getLogger(__name__)

class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    Implements a robust retry mechanism for API calls.
    """
    def __init__(self, api_settings: ApiKeySettings):
        self.api_settings = api_settings
        self.client = httpx.AsyncClient(timeout=60.0)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _make_request(self, url: str, headers: dict, data: dict, response_model: Type[BaseModel]) -> BaseModel:
        """
        Makes an asynchronous HTTP request with retry logic and timeout handling.
        """
        try:
            response = await self.client.post(url, headers=headers, json=data)
            response.raise_for_status()
            
            # Assuming the response contains a JSON object that can be parsed into the response_model
            # This part will need to be adapted based on the actual API response structure
            # For many models, this might be in a `choices[0].message.content` field
            raw_response_content = response.json()
            # This is a simplification. Real implementation needs to extract the JSON content
            # from the specific provider's response structure.
            content_str = self._extract_content(raw_response_content)
            
            parsed_content = json.loads(content_str)
            return response_model(**parsed_content)
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            raise
        except (httpx.RequestError, json.JSONDecodeError) as e:
            logger.error(f"An error occurred during API request or JSON parsing: {e}")
            raise
        except Exception as e:
            logger.exception("An unexpected error occurred in _make_request")
            raise

    def _get_prompt(self, task: str, topic: str, output_model: Type[BaseModel]) -> str:
        """Constructs a standardized prompt for a given task."""
        schema = output_model.model_json_schema()
        return f"""
        You are an expert content creator for social media.
        Your task is to {task} for a reel about '{topic}'.
        
        Please provide the output in a JSON format that strictly adheres to the following schema.
        Do not include any other text, explanations, or markdown formatting.
        The JSON object must be the only thing you output.

        JSON Schema:
        {json.dumps(schema, indent=2)}
        """

    @abstractmethod
    def _extract_content(self, response_data: dict) -> str:
        """Extracts the string content from the provider's specific response format."""
        pass

    @abstractmethod
    async def generate_script(self, topic: str) -> Script:
        pass

    @abstractmethod
    async def generate_keywords(self, script_text: str) -> Keywords:
        pass

    @abstractmethod
    async def generate_caption(self, script_text: str) -> Caption:
        pass
    
    @abstractmethod
    async def generate_hashtags(self, script_text: str) -> Hashtags:
        pass

    @abstractmethod
    async def generate_script_and_keywords(self, topic: str, style: str) -> ScriptAndKeywords:
        """Generate both script and keywords in a single API call for efficiency."""
        pass

    async def generate_metadata(self, topic: str) -> Metadata:
        """
        Generates all metadata for a given topic in a single pass.
        This is often more efficient than calling each generation method separately.
        """
        logger.info(f"Generating full metadata for topic: {topic}")
        script = await self.generate_script(topic)
        script_text = " ".join(script.scenes)
        
        keywords = await self.generate_keywords(script_text)
        caption = await self.generate_caption(script_text)
        hashtags = await self.generate_hashtags(script_text)
        
        return Metadata(
            script=script,
            keywords=keywords,
            caption=caption,
            hashtags=hashtags
        )

class OpenAIProvider(BaseLLMProvider):
    """Concrete implementation for OpenAI's API."""
    
    def _extract_content(self, response_data: dict) -> str:
        return response_data['choices'][0]['message']['content']

    async def _call_openai(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        url = "https://api.openai.com/v1/chat/completions"
        # Use service account key if available, otherwise fall back to regular API key
        api_key = self.api_settings.OPENAI_SERVICE_ACCOUNT_API_KEY or self.api_settings.OPENAI_API_KEY
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-4-turbo",  # Or your preferred model
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }
        return await self._make_request(url, headers, data, response_model)

    async def generate_script(self, topic: str) -> Script:
        prompt = self._get_prompt(task="generate a script", topic=topic, output_model=Script)
        return await self._call_openai(prompt, Script)

    async def generate_keywords(self, script_text: str) -> Keywords:
        prompt = self._get_prompt(task="extract keywords", topic=script_text, output_model=Keywords)
        return await self._call_openai(prompt, Keywords)

    async def generate_caption(self, script_text: str) -> Caption:
        prompt = self._get_prompt(task="generate a caption", topic=script_text, output_model=Caption)
        return await self._call_openai(prompt, Caption)

    async def generate_hashtags(self, script_text: str) -> Hashtags:
        prompt = self._get_prompt(task="generate hashtags", topic=script_text, output_model=Hashtags)
        return await self._call_openai(prompt, Hashtags)

    async def generate_script_and_keywords(self, topic: str, style: str) -> ScriptAndKeywords:
        """Generate both script and keywords in a single API call for efficiency."""
        prompt = f"""
        You are an expert content creator for social media.
        Your task is to generate a script and search keywords for a reel about '{topic}' in a '{style}' style.
        
        Please provide the output in a JSON format that strictly adheres to the following schema.
        Do not include any other text, explanations, or markdown formatting.
        The JSON object must be the only thing you output.

        JSON Schema:
        {{
            "script": "The full script text as a single string, suitable for a {style} style reel.",
            "search_keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"]
        }}
        """
        return await self._call_openai(prompt, ScriptAndKeywords)

# Placeholder implementations for other providers
class GeminiProvider(BaseLLMProvider):
    """Concrete implementation for Google's Gemini API."""
    
    def _extract_content(self, response_data: dict) -> str:
        # Extract content from Gemini API response structure
        # Gemini typically returns: { "candidates": [ { "content": { "parts": [ { "text": "..." } ] } } ] }
        try:
            return response_data['candidates'][0]['content']['parts'][0]['text']
        except (KeyError, IndexError) as e:
            logger.error(f"Failed to extract content from Gemini response: {e}")
            raise

    async def _call_gemini(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_settings.GEMINI_API_KEY}"
        headers = {
            "Content-Type": "application/json"
        }
        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "topK": 1,
                "topP": 1,
                "maxOutputTokens": 2048,
            }
        }
        return await self._make_request(url, headers, data, response_model)

    async def generate_script(self, topic: str) -> Script:
        prompt = self._get_prompt(task="generate a script", topic=topic, output_model=Script)
        return await self._call_gemini(prompt, Script)

    async def generate_keywords(self, script_text: str) -> Keywords:
        prompt = self._get_prompt(task="extract keywords", topic=script_text, output_model=Keywords)
        return await self._call_gemini(prompt, Keywords)

    async def generate_caption(self, script_text: str) -> Caption:
        prompt = self._get_prompt(task="generate a caption", topic=script_text, output_model=Caption)
        return await self._call_gemini(prompt, Caption)

    async def generate_hashtags(self, script_text: str) -> Hashtags:
        prompt = self._get_prompt(task="generate hashtags", topic=script_text, output_model=Hashtags)
        return await self._call_gemini(prompt, Hashtags)

    async def generate_script_and_keywords(self, topic: str, style: str) -> ScriptAndKeywords:
        """Generate both script and keywords in a single API call for efficiency."""
        prompt = f"""
        You are an expert content creator for social media.
        Your task is to generate a script and search keywords for a reel about '{topic}' in a '{style}' style.
        
        Please provide the output in a JSON format that strictly adheres to the following schema.
        Do not include any other text, explanations, or markdown formatting.
        The JSON object must be the only thing you output.

        JSON Schema:
        {{
            "script": "The full script text as a single string, suitable for a {style} style reel.",
            "search_keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"]
        }}
        """
        return await self._call_gemini(prompt, ScriptAndKeywords)

class DeepSeekProvider(BaseLLMProvider):
    def _extract_content(self, response_data: dict) -> str:
        # This will need to be adapted to the DeepSeek API response structure
        return "Not Implemented"
    async def generate_script(self, topic: str) -> Script:
        raise NotImplementedError
    async def generate_keywords(self, script_text: str) -> Keywords:
        raise NotImplementedError
    async def generate_caption(self, script_text: str) -> Caption:
        raise NotImplementedError
    async def generate_hashtags(self, script_text: str) -> Hashtags:
        raise NotImplementedError
    async def generate_script_and_keywords(self, topic: str, style: str) -> ScriptAndKeywords:
        raise NotImplementedError
