# providers/base_provider.py
from abc import ABC, abstractmethod

class BaseProvider(ABC):
    @abstractmethod
    async def perform_task(self, *args, **kwargs):
        pass

# providers/llm_provider.py
# providers/tts_provider.py
# providers/caption_provider.py
# providers/video_sourcing_provider.py
# providers/video_analysis_provider.py
