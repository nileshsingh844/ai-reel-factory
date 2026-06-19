"""Logs page - view application and project logs."""

from nicegui import ui
from db.database import SessionLocal
from models.models import Log
from ui.utils import create_header, format_date, COLORS

@ui.page('/logs')
def logs_page():
    """Logs viewer page."""
    
    create_header("Logs")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        
        # --- Filters ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Filters").classes("text-lg font-semibold")
                
                with ui.row().classes("w-full gap-4"):
                    level_filter = ui.select(
                        ["All", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                        label="Log Level",
                        value="All"
                    ).classes("flex-grow")
                    
                    project_filter = ui.input(
                        label="Project ID (optional)",
                        placeholder="Filter by project UUID"
                    ).classes("flex-grow")
                    
                    def apply_filters():
                        load_logs()
                    
                    ui.button("Apply Filters", on_click=apply_filters).props("color=primary")
        
        # --- Logs Table ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Recent Logs").classes("text-lg font-semibold")
                
                logs_table = ui.aggrid({
                    "columnDefs": [
                        {"field": "level", "headerName": "Level", "width": 100},
                        {"field": "message", "headerName": "Message", "flex": 2},
                        {"field": "project_id", "headerName": "Project", "flex": 1},
                        {"field": "context", "headerName": "Context", "flex": 1},
                        {"field": "created_at", "headerName": "Timestamp", "width": 180},
                    ],
                    "rowData": [],
                    "domLayout": "autoHeight",
                }).classes("w-full")
                
                def load_logs():
                    """Load logs from database."""
                    try:
                        db = SessionLocal()
                        query = db.query(Log)
                        
                        # Apply filters
                        if level_filter.value != "All":
                            query = query.filter(Log.level == level_filter.value)
                        
                        if project_filter.value:
                            query = query.filter(Log.project_id.like(f"%{project_filter.value}%"))
                        
                        logs = query.order_by(Log.created_at.desc()).limit(1000).all()
                        
                        rows = []
                        for log in logs:
                            context_str = str(log.context or {})[:50] if log.context else "N/A"
                            rows.append({
                                "level": log.level,
                                "message": log.message,
                                "project_id": str(log.project_id)[:8] + "..." if log.project_id else "System",
                                "context": context_str,
                                "created_at": format_date(log.created_at),
                            })
                        
                        logs_table.options["rowData"] = rows
                        logs_table.update()
                        db.close()
                    except Exception as e:
                        print(f"Error loading logs: {e}")
                
                load_logs()
                ui.timer(5.0, load_logs)
