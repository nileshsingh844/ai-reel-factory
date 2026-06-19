"""Workflow page - shows detailed workflow for a specific project."""

from nicegui import ui
from uuid import UUID
from db.database import SessionLocal
from models.models import Project
from ui.utils import create_header, status_badge, format_date, COLORS

@ui.page('/workflow/{project_id}')
def workflow_page(project_id: str):
    """Workflow page for a specific project."""
    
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
    
    create_header(f"Workflow: {project.name}")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        
        # --- Project Header Card ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                with ui.row().classes("w-full items-start"):
                    with ui.column().classes("flex-grow gap-2"):
                        ui.label(project.name).classes("text-2xl font-bold")
                        ui.label(f"Topic: {project.topic}").classes("text-gray-600")
                        
                        with ui.row().classes("gap-4"):
                            status_badge(getattr(project, 'status', 'Created'))
                            ui.label(f"Created: {format_date(project.created_at)}")
                    
                    ui.button("Back to Projects", on_click=lambda: ui.navigate.to("/projects")).props("flat")
        
        # --- Workflow States ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Workflow Progress").classes("text-lg font-semibold")
                
                # Define workflow states
                states = [
                    ("CREATED", "Project Created", "check_circle"),
                    ("SCRIPT_READY", "Script Generated", "description"),
                    ("KEYWORDS_READY", "Keywords Extracted", "tag"),
                    ("VIDEOS_READY", "Videos Downloaded", "video_library"),
                    ("VOICE_READY", "Voiceover Generated", "mic"),
                    ("CAPTIONS_READY", "Captions Generated", "closed_caption"),
                    ("TIMELINE_READY", "Timeline Built", "timeline"),
                    ("RENDERING", "Rendering Video", "animation"),
                    ("COMPLETED", "Completed", "done_all"),
                ]
                
                current_state = getattr(project, 'status', 'CREATED')
                
                with ui.column().classes("w-full gap-3"):
                    for i, (state_key, state_label, icon) in enumerate(states):
                        is_completed = current_state == state_key or (i < [s[0] for s in states].index(current_state) if current_state in [s[0] for s in states] else -1)
                        is_current = current_state == state_key
                        
                        with ui.row().classes(f"w-full items-center gap-4 p-3 rounded {'bg-blue-50' if is_current else 'bg-gray-50' if is_completed else 'bg-white'}"):
                            status_icon = "check_circle" if is_completed else "circle" if is_current else "radio_button_unchecked"
                            icon_color = "green" if is_completed else "blue" if is_current else "gray"
                            ui.icon(status_icon, size="lg").classes(f"text-{icon_color}-500")
                            
                            with ui.column().classes("flex-grow"):
                                ui.label(state_label).classes(f"{'font-semibold' if is_current else ''}")
                            
                            if is_completed:
                                ui.icon("check", size="sm").classes("text-green-500")
        
        # --- Project Details ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Project Details").classes("text-lg font-semibold")
                
                with ui.grid(columns=2).classes("w-full gap-4"):
                    with ui.column():
                        ui.label("Style").classes("text-gray-600 text-sm font-semibold")
                        ui.label(getattr(project, 'style', 'N/A')).classes("text-lg")
                    
                    with ui.column():
                        ui.label("Duration").classes("text-gray-600 text-sm font-semibold")
                        ui.label(f"{getattr(project, 'duration_seconds', 0)} seconds").classes("text-lg")
                    
                    with ui.column():
                        ui.label("Voice").classes("text-gray-600 text-sm font-semibold")
                        ui.label(getattr(project, 'voice', 'N/A')).classes("text-lg")
                    
                    with ui.column():
                        ui.label("Status").classes("text-gray-600 text-sm font-semibold")
                        status_badge(getattr(project, 'status', 'Created'))
        
        # --- Output ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Output").classes("text-lg font-semibold")
                
                output_path = getattr(project, 'output_path', None)
                if output_path:
                    ui.label(f"Output: {output_path}").classes("text-sm text-gray-600")
                else:
                    ui.label("Output video will be available once rendering is complete.").classes("text-sm text-gray-500")
        
        # --- Action Buttons ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                with ui.row().classes("w-full gap-2"):
                    ui.button("Back to Projects", on_click=lambda: ui.navigate.to("/projects")).props("flat")
                    ui.button("Generate Script", on_click=lambda: ui.navigate.to(f"/scripts/{project.uuid}")).props("color=primary")
