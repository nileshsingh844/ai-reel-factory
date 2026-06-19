from dependency_injector import containers, providers

from config.settings import Settings
from providers.llm_provider import (
    BaseLLMProvider,
    OpenAIProvider,
    GeminiProvider,
    DeepSeekProvider,
)
from providers.groq_provider import GroqProvider
from providers.ollama_provider import OllamaProvider

from providers.video_sourcing_provider import (
    BaseVideoSourcingProvider,
    PexelsProvider,
    PixabayProvider
)

from providers.tts_provider import EdgeTTSProvider, PiperProvider
from providers.caption_provider import FasterWhisperProvider
from rendering_engine.renderer import Renderer
from .pipeline import ReelPipeline

class Container(containers.DeclarativeContainer):
    """
    The main dependency injection container for the application.
    """
    
    # Configuration
    config = providers.Singleton(Settings)

    # LLM Provider Factory
    llm_provider = providers.Factory(
        BaseLLMProvider,
        api_settings=config.provided.api_keys,
    )
    
    # Example of how to specify a provider:
    # In your main application logic, you could do:
    # llm_service = container.llm_provider.override(providers.Factory(OpenAIProvider))
    # This makes it easy to switch between them.

    # We can also make it config-driven:
    llm_provider_factory = providers.Selector(
        config.provided.app.LLM_PROVIDER,
        openai=providers.Factory(OpenAIProvider, api_settings=config.provided.api_keys),
        gemini=providers.Factory(GeminiProvider, api_settings=config.provided.api_keys),
        deepseek=providers.Factory(DeepSeekProvider, api_settings=config.provided.api_keys),
        groq=providers.Factory(GroqProvider, api_key=config.provided.api_keys.GROQ_API_KEY),
        ollama=providers.Factory(OllamaProvider, api_url=config.provided.api_keys.OLLAMA_API_URL),
    )

    # Video Sourcing Provider Factory
    video_sourcing_provider_factory = providers.Selector(
        config.provided.app.VIDEO_PROVIDER,
        pexels=providers.Factory(
            PexelsProvider,
            api_settings=config.provided.api_keys,
            storage_settings=config.provided.storage,
        ),
        pixabay=providers.Factory(
            PixabayProvider,
            api_settings=config.provided.api_keys,
            storage_settings=config.provided.storage,
        ),
    )

    # TTS Provider Factory
    tts_provider_factory = providers.Selector(
        config.provided.app.TTS_PROVIDER,
        edge=providers.Factory(
            EdgeTTSProvider,
            storage_settings=config.provided.storage,
        ),
        piper=providers.Factory(
            PiperProvider,
            storage_settings=config.provided.storage,
        ),
    )

    # Caption Provider Singleton
    caption_provider = providers.Singleton(
        FasterWhisperProvider,
        whisper_settings=config.provided.whisper
    )

    # Rendering Engine
    renderer = providers.Singleton(Renderer)

    # Main Business Logic Pipeline
    reel_pipeline = providers.Factory(
        ReelPipeline,
        llm_provider=llm_provider_factory,
        video_sourcing_provider=video_sourcing_provider_factory,
        tts_provider=tts_provider_factory,
        caption_provider=caption_provider,
        renderer=renderer,
        storage_path=config.provided.storage.HOT_PATH,
    )

    # Add other core services like database, queue manager etc. here
