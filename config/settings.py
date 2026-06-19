from pydantic_settings import BaseSettings
from config.secrets import (
    get_secret, get_groq_api_key, get_ollama_url,
    get_pexels_key, get_pixabay_key, get_gemini_api_key,
    get_openai_service_account_key
)

class AppSettings(BaseSettings):
    """General application settings."""
    model_config = {"env_prefix": "APP_", "strict": False}
    
    LOG_LEVEL: str = "INFO"
    LLM_PROVIDER: str = "groq"  # "openai", "gemini", "deepseek", "groq", or "ollama"
    VIDEO_PROVIDER: str = "pexels" # "pexels" or "pixabay"
    TTS_PROVIDER: str = "edge"     # "edge" or "piper"
    
class StorageSettings(BaseSettings):
    """Storage settings."""
    model_config = {"env_prefix": "STORAGE_", "strict": False}

    HOT_PATH: str = "/home/nilesh/Desktop/reel_project/storage/hot"
    COLD_PATH: str = "/home/nilesh/Desktop/reel_project/storage/cold"

class ApiKeySettings(BaseSettings):
    """API key settings - reads from environment variables or GitHub Secrets."""
    model_config = {"env_prefix": "API_", "strict": False}

    # LLM Providers
    GROQ_API_KEY: str = ""  # https://console.groq.com - via GitHub Secrets
    OLLAMA_API_URL: str = "http://localhost:11434"  # Local Ollama instance
    GEMINI_API_KEY: str = ""  # Google Gemini API - via GitHub Secrets
    OPENAI_SERVICE_ACCOUNT_API_KEY: str = ""  # OpenAI Service Account - via GitHub Secrets
    
    # Video Sources
    PEXELS_API_KEY: str = ""  # Via GitHub Secrets
    PIXABAY_API_KEY: str = ""  # Via GitHub Secrets
    
    # Legacy (for backward compatibility)
    OPENAI_API_KEY: str = ""
    
    def __init__(self, **data):
        """Initialize with secrets loaded from environment or GitHub."""
        super().__init__(**data)
        
        # Override with secrets if available
        if not self.GROQ_API_KEY:
            self.GROQ_API_KEY = get_groq_api_key()
        if not self.OLLAMA_API_URL or self.OLLAMA_API_URL == "http://localhost:11434":
            self.OLLAMA_API_URL = get_ollama_url()
        if not self.PEXELS_API_KEY:
            self.PEXELS_API_KEY = get_pexels_key()
        if not self.PIXABAY_API_KEY:
            self.PIXABAY_API_KEY = get_pixabay_key()
        if not self.GEMINI_API_KEY:
            self.GEMINI_API_KEY = get_gemini_api_key()
        if not self.OPENAI_SERVICE_ACCOUNT_API_KEY:
            self.OPENAI_SERVICE_ACCOUNT_API_KEY = get_openai_service_account_key()

class WhisperSettings(BaseSettings):
    """Settings for the Faster Whisper subtitle provider."""
    model_config = {"env_prefix": "WHISPER_", "strict": True}
    
    # Options: "tiny", "base", "small", "medium", "large-v3"
    MODEL_SIZE: str = "base"
    
    # Options for CPU: "int8", "float32"
    # "int8" is faster but slightly less accurate. Ideal for this hardware.
    COMPUTE_TYPE: str = "int8"
    
    # Options: "cpu", "cuda"
    DEVICE: str = "cpu"

class Settings(BaseSettings):
    app: AppSettings = AppSettings()
    storage: StorageSettings = StorageSettings()
    api_keys: ApiKeySettings = ApiKeySettings()
    whisper: WhisperSettings = WhisperSettings()

# Single instance to be used across the application
settings = Settings()
