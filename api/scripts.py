"""API endpoints for script generation and management."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
import time
import logging
from uuid import UUID
import json

from db.database import SessionLocal, get_db
from models.models import Script, Project
from config.settings import Settings
from providers.groq_provider import GroqProvider
from providers.ollama_provider import OllamaProvider

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/scripts", tags=["scripts"])

settings = Settings()

class GenerateScriptRequest(BaseModel):
    project_id: UUID
    topic: str
    style: str = "Informative"
    provider: str = "groq"  # "groq" or "ollama"

class GenerateScriptResponse(BaseModel):
    script: str
    prompt: str
    raw_response: str
    provider: str
    model: str
    execution_time: float
    token_usage: Optional[dict] = None

def _get_llm_provider(provider_name: str, model: Optional[str] = None):
    """Get the appropriate LLM provider instance."""
    
    if provider_name.lower() == "groq":
        if not settings.api_keys.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not set. Get it from https://console.groq.com")
        return GroqProvider(
            api_key=settings.api_keys.GROQ_API_KEY,
            model=model or "mixtral-8x7b-32768"
        )
    
    elif provider_name.lower() == "ollama":
        return OllamaProvider(
            api_url=settings.api_keys.OLLAMA_API_URL,
            model=model or "mistral"
        )
    
    else:
        raise ValueError(f"Unsupported provider: {provider_name}")

@router.post("/generate", response_model=GenerateScriptResponse)
async def generate_script(request: GenerateScriptRequest, db = Depends(get_db)):
    """Generate script using the configured LLM provider."""
    
    try:
        # Fetch project
        project = db.query(Project).filter(Project.uuid == request.project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get LLM provider
        llm_provider = _get_llm_provider(request.provider)
        
        # Create prompt for logging/storage
        prompt = f"""Generate a compelling {request.style.lower()} video script about: {request.topic}

Requirements:
- Length: 30-45 seconds of speaking time (approximately 75-110 words)
- Tone: {request.style}
- Format: Natural, conversational language
- Include: Hook, main message, call-to-action
- Avoid: Jargon, overly technical terms
- Be engaging and memorable"""
        
        # Call LLM provider
        result = await llm_provider.generate_script(request.topic, request.style)
        
        # Prepare metadata
        metadata = {
            "provider": result["provider"],
            "model": result["model"],
            "execution_time": result["execution_time"],
            "token_usage": result["token_usage"],
            "style": request.style,
        }
        
        # Store in database
        db_script = Script(
            project_id=request.project_id,
            content=result["content"],
            prompt=prompt,
            raw_response=json.dumps(result),
            generation_metadata=metadata,
        )
        db.add(db_script)
        db.commit()
        db.refresh(db_script)
        
        return GenerateScriptResponse(
            script=result["content"],
            prompt=prompt,
            raw_response=json.dumps(result),
            provider=result["provider"],
            model=result["model"],
            execution_time=result["execution_time"],
            token_usage=result["token_usage"],
        )
    
    except ValueError as e:
        logger.error(f"Configuration error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except RuntimeError as e:
        logger.error(f"Runtime error: {str(e)}")
        raise HTTPException(status_code=503, detail=str(e))
    
    except Exception as e:
        logger.error(f"Error generating script: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
