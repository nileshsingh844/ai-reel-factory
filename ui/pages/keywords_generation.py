"""Keywords Generation page (placeholder for now)."""

from nicegui import ui
from uuid import UUID
from db.database import SessionLocal
from models.models import Project
from ui.utils import create_header

@ui.page('/keywords/{project_id}')
def keywords_generation_page(project_id: str):
    """Keywords generation page (placeholder)."""
    
    try:
        project_uuid = UUID(project_id)
    except ValueError:
        ui.label("Invalid project ID").classes("text-red-500")
        return
    
    # Fetch project from database
    try:
        db = SessionLocal()
        project = db.query(Project).filter(Project.uuid == project_uuid).first()
        db.close()
        
        if not project:
            ui.label("Project not found").classes("text-red-500")
            return
    except Exception as e:
        ui.label(f"Error loading project: {str(e)}").classes("text-red-500")
        return
    
    create_header(f"Extract Keywords: {project.name}")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        ui.label("Keywords extraction page coming soon...").classes("text-gray-500 text-center")
        ui.button("Back to Script", on_click=lambda: ui.navigate.to(f"/scripts/{project.uuid}")).props("flat")
