from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from orchestrator.container import Container
from orchestrator.pipeline import ReelPipeline
from config.logging import setup_logging
from ui.app import setup_ui, REELS_DIR
from db.database import init_db
from api.scripts import router as scripts_router
from nicegui import ui
from fastapi.staticfiles import StaticFiles

class ReelRequest(BaseModel):
    topic: str
    style: str = "informative"
    voice: str = "en-US-AriaNeural"
    duration_seconds: int = 30

def create_app() -> FastAPI:
    """
    Application factory, creating a FastAPI application.
    """
    
    container = Container()
    
    # Setup logging
    setup_logging()
    
    # Initialize database
    init_db()

    app = FastAPI()
    app.container = container
    
    # Include API routers
    app.include_router(scripts_router)
    
    @app.get("/")
    async def root():
        return {"message": "AI Reel Factory is running"}

    @app.post("/create_reel/")
    async def create_reel_endpoint(request: ReelRequest, background_tasks: BackgroundTasks):
        """
        Endpoint to trigger the creation of a new reel.
        This runs as a background task and returns immediately.
        """
        reel_pipeline = app.container.reel_pipeline()
        
        # Run the pipeline in the background
        background_tasks.add_task(
            reel_pipeline.create_reel,
            topic=request.topic,
            style=request.style,
            voice=request.voice,
            duration_seconds=request.duration_seconds
        )
        
        return {
            "status": "success",
            "message": f"Reel creation for topic '{request.topic}' has been started in the background."
        }

    # Add routers here in the future
    # from .api import router as api_router
    # app.include_router(api_router)
    
    # Use FastAPI to serve the static reel videos.
    # This is a cleaner approach than using NiceGUI's static files for this.
    app.mount("/reels", StaticFiles(directory=REELS_DIR), name="reels")

    # Mount the NiceGUI app. The page will be discovered automatically.
    ui.run_with(app, storage_secret="a_random_secret_for_ui_storage")

    return app

app = create_app()
