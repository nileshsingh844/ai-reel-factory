"""Projects page - main dashboard with project creation and management."""

from nicegui import ui
import httpx
from datetime import datetime, timedelta
from uuid import uuid4
from db.database import SessionLocal
from repositories import project_repo
from models.models import Project
from ui.utils import create_header, status_badge, format_date, navigate_to, COLORS

@ui.page('/projects')
def projects_page():
    """Main projects dashboard."""
    
    create_header("Projects")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        # --- Create Project Card ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Create New Project").classes("text-lg font-semibold")
                
                project_name_input = ui.input(
                    label="Project Name",
                    placeholder="My Awesome Reel"
                ).classes("w-full")
                
                topic_input = ui.input(
                    label="Topic",
                    placeholder="e.g., AI in Healthcare, Web Development Tips"
                ).classes("w-full")
                
                with ui.row().classes("w-full gap-4"):
                    style_select = ui.select(
                        ["Informative", "Funny", "Inspirational", "Minimalist", "Educational"],
                        label="Style",
                        value="Informative"
                    ).classes("flex-grow")
                    
                    duration_input = ui.number(
                        label="Duration (seconds)",
                        value=30,
                        min=15,
                        max=120
                    ).classes("flex-grow")
                
                voice_select = ui.select(
                    ["en-US-AriaNeural", "en-US-GuyNeural", "en-GB-SoniaNeural", "en-AU-NatashaNeural"],
                    label="Voice",
                    value="en-US-AriaNeural"
                ).classes("w-full")
                
                async def create_project():
                    """Handle project creation."""
                    name = project_name_input.value
                    topic = topic_input.value
                    
                    if not name or not topic:
                        ui.notify("Please fill in all required fields.", color="negative")
                        return
                    
                    try:
                        db = SessionLocal()
                        
                        # Create project in database
                        project = Project(
                            uuid=uuid4(),
                            name=name,
                            topic=topic,
                            style=style_select.value,
                            duration_seconds=int(duration_input.value),
                            voice=voice_select.value
                        )
                        db.add(project)
                        db.commit()
                        db.refresh(project)
                        
                        ui.notify(f"Project '{name}' created successfully!", color="positive")
                        
                        # Clear inputs
                        project_name_input.value = ""
                        topic_input.value = ""
                        style_select.value = "Informative"
                        duration_input.value = 30
                        voice_select.value = "en-US-AriaNeural"
                        
                        # Refresh table
                        update_projects_table()
                        
                        db.close()
                    except Exception as e:
                        ui.notify(f"Error creating project: {str(e)}", color="negative")
                
                with ui.row().classes("w-full justify-end gap-2"):
                    ui.button("Cancel").props("flat")
                    ui.button("Create Project", on_click=create_project).props("color=primary")
        
        # --- Recent Projects Table ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Recent Projects").classes("text-lg font-semibold")
                
                projects_table = ui.aggrid({
                    "columnDefs": [
                        {"field": "name", "headerName": "Project Name", "width": 200},
                        {"field": "topic", "headerName": "Topic", "flex": 1},
                        {"field": "status", "headerName": "Status", "width": 120},
                        {"field": "current_step", "headerName": "Current Step", "width": 150},
                        {"field": "created_at", "headerName": "Created Date", "width": 180},
                        {"field": "completion", "headerName": "Completion %", "width": 120},
                    ],
                    "rowData": [],
                    "domLayout": "autoHeight",
                }).classes("w-full")
                
                def update_projects_table():
                    """Update the projects table with data from database."""
                    try:
                        db = SessionLocal()
                        projects = db.query(Project).order_by(Project.created_at.desc()).all()
                        
                        rows = []
                        for proj in projects:
                            rows.append({
                                "id": str(proj.uuid),
                                "name": proj.name,
                                "topic": proj.topic,
                                "status": getattr(proj, 'status', 'Created'),
                                "current_step": getattr(proj, 'current_step', 'N/A'),
                                "created_at": format_date(proj.created_at),
                                "completion": getattr(proj, 'completion_percentage', 0),
                            })
                        
                        projects_table.options["rowData"] = rows
                        projects_table.update()
                        
                        db.close()
                    except Exception as e:
                        print(f"Error fetching projects: {e}")
                
                # Initial load
                update_projects_table()
                
                # Refresh timer
                ui.timer(5.0, update_projects_table)
                
                def on_row_click(e):
                    """Handle row click to navigate to workflow page."""
                    if e.args and "data" in e.args:
                        project_id = e.args["data"].get("id")
                        if project_id:
                            ui.navigate.to(f"/workflow/{project_id}")
                
                projects_table.on_row_click(on_row_click)
        
        # --- Quick Actions ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Quick Actions").classes("text-lg font-semibold")
                
                selected_project_id = {"value": None}
                
                def update_selected_project():
                    """Update selected project from table."""
                    # Get the first row data if available
                    if projects_table.options.get("rowData"):
                        selected_project_id["value"] = projects_table.options["rowData"][0].get("id")
                
                def generate_script_for_selected():
                    """Navigate to script generation for selected project."""
                    update_selected_project()
                    if selected_project_id["value"]:
                        ui.navigate.to(f"/scripts/{selected_project_id['value']}")
                    else:
                        ui.notify("Please create or select a project first.", color="warning")
                
                def view_workflow_for_selected():
                    """Navigate to workflow for selected project."""
                    update_selected_project()
                    if selected_project_id["value"]:
                        ui.navigate.to(f"/workflow/{selected_project_id['value']}")
                    else:
                        ui.notify("Please create or select a project first.", color="warning")
                
                with ui.row().classes("w-full gap-2"):
                    ui.button("Generate Script", on_click=generate_script_for_selected).props("color=primary")
                    ui.button("View Workflow", on_click=view_workflow_for_selected).props("outline")
