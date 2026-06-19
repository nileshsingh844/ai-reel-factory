"""Secret management and configuration utilities."""

import os
from pathlib import Path
from dotenv import load_dotenv

def load_env_file():
    """Load environment variables from .env file if it exists."""
    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file, override=False)

def get_secret(key: str, default: str = "") -> str:
    """
    Get a secret from environment variables.
    Works with both local .env files and GitHub Secrets.
    
    GitHub Secrets are automatically available as environment variables
    in GitHub Actions workflows.
    
    For local development, use a .env file with the same variable names.
    """
    return os.environ.get(key, default)

def get_groq_api_key() -> str:
    """Get Groq API key from environment."""
    key = get_secret("API_GROQ_API_KEY", "")
    if not key:
        # Try alternative names
        key = get_secret("GROQ_API_KEY", "")
    return key

def get_ollama_url() -> str:
    """Get Ollama URL from environment."""
    url = get_secret("API_OLLAMA_API_URL", "http://localhost:11434")
    if not url:
        # Try alternative name
        url = get_secret("OLLAMA_API_URL", "http://localhost:11434")
    return url

def get_pexels_key() -> str:
    """Get Pexels API key from environment."""
    key = get_secret("API_PEXELS_API_KEY", "")
    if not key:
        key = get_secret("PEXELS_API_KEY", "")
    return key

def get_pixabay_key() -> str:
    """Get Pixabay API key from environment."""
    key = get_secret("API_PIXABAY_API_KEY", "")
    if not key:
        key = get_secret("PIXABAY_API_KEY", "")
    return key

def get_gemini_api_key() -> str:
    """Get Gemini API key from environment."""
    key = get_secret("API_GEMINI_API_KEY", "")
    if not key:
        key = get_secret("GEMINI_API_KEY", "")
    return key

def get_openai_service_account_key() -> str:
    """Get OpenAI Service Account API key from environment."""
    key = get_secret("API_OPENAI_SERVICE_ACCOUNT_API_KEY", "")
    if not key:
        key = get_secret("OPENAI_SERVICE_ACCOUNT_API_KEY", "")
    return key

# Load .env file at module import time for local development
load_env_file()
