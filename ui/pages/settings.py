"""Settings page - application configuration and settings."""

from nicegui import ui
from ui.utils import create_header, COLORS

@ui.page('/settings')
def settings_page():
    """Settings page."""
    
    create_header("Settings")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        
        # --- API Configuration ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("API Configuration").classes("text-lg font-semibold")
                
                api_url = ui.input(
                    label="API Base URL",
                    value="http://127.0.0.1:8000",
                    placeholder="https://api.example.com"
                ).classes("w-full")
                
                api_timeout = ui.number(
                    label="Request Timeout (seconds)",
                    value=30,
                    min=5,
                    max=300
                ).classes("w-full")
        
        # --- LLM Settings ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("LLM Provider").classes("text-lg font-semibold")
                
                llm_provider = ui.select(
                    ["OpenAI", "Gemini", "DeepSeek"],
                    label="Provider",
                    value="OpenAI"
                ).classes("w-full")
                
                llm_model = ui.input(
                    label="Model",
                    value="gpt-4",
                    placeholder="gpt-4 or gemini-pro"
                ).classes("w-full")
                
                api_key = ui.input(
                    label="API Key",
                    password=True,
                    placeholder="Enter your API key"
                ).classes("w-full")
        
        # --- Video Settings ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Video Processing").classes("text-lg font-semibold")
                
                video_source = ui.select(
                    ["Pexels", "Pixabay"],
                    label="Video Source",
                    value="Pexels"
                ).classes("w-full")
                
                output_quality = ui.select(
                    ["1080p", "720p", "480p"],
                    label="Output Quality",
                    value="1080p"
                ).classes("w-full")
        
        # --- TTS Settings ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Text-to-Speech").classes("text-lg font-semibold")
                
                tts_provider = ui.select(
                    ["edge-tts", "piper-tts", "gTTS"],
                    label="TTS Provider",
                    value="edge-tts"
                ).classes("w-full")
        
        # --- Storage Settings ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Storage").classes("text-lg font-semibold")
                
                storage_path = ui.input(
                    label="Output Directory",
                    value="/home/nilesh/Desktop/reel_project/storage",
                    placeholder="/path/to/storage"
                ).classes("w-full")
                
                auto_cleanup = ui.checkbox("Auto-cleanup old projects (30+ days old)")
        
        # --- Actions ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Actions").classes("text-lg font-semibold")
                
                with ui.row().classes("w-full gap-2"):
                    def save_settings():
                        ui.notify("Settings saved successfully!", color="positive")
                    
                    def reset_settings():
                        ui.notify("Settings reset to defaults.", color="info")
                    
                    ui.button("Save Settings", on_click=save_settings).props("color=primary")
                    ui.button("Reset to Defaults", on_click=reset_settings).props("flat")
        
        # --- About ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-2 p-6"):
                ui.label("About").classes("text-lg font-semibold")
                ui.label("AI Reel Factory v1.0.0").classes("text-gray-600")
                ui.label("An intelligent video generation platform powered by AI").classes("text-gray-600 text-sm")
