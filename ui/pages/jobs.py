"""Jobs page - manage background jobs and task queue."""

from nicegui import ui
from db.database import SessionLocal
from models.models import Job
from ui.utils import create_header, status_badge, format_date, COLORS

@ui.page('/jobs')
def jobs_page():
    """Jobs management page."""
    
    create_header("Jobs")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        
        # --- Jobs Stats Cards ---
        with ui.row().classes("w-full gap-4"):
            stats_containers = {
                "total": ("Total Jobs", "0", "#3b82f6"),
                "pending": ("Pending", "0", "#f59e0b"),
                "completed": ("Completed", "0", "#10b981"),
                "failed": ("Failed", "0", "#ef4444"),
            }
            
            stats_labels = {}
            for stat_key, (label, initial_val, color) in stats_containers.items():
                with ui.card().classes("flex-grow dashboard-card"):
                    with ui.column().classes("gap-2 p-4"):
                        ui.label(label).classes("text-gray-600 text-sm font-semibold")
                        stats_labels[stat_key] = ui.label(initial_val).classes("text-2xl font-bold")
        
        # --- Jobs Table ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Recent Jobs").classes("text-lg font-semibold")
                
                jobs_table = ui.aggrid({
                    "columnDefs": [
                        {"field": "id", "headerName": "ID", "width": 100},
                        {"field": "project_name", "headerName": "Project", "flex": 1},
                        {"field": "task_name", "headerName": "Task", "flex": 1},
                        {"field": "status", "headerName": "Status", "width": 120},
                        {"field": "created_at", "headerName": "Created", "width": 180},
                        {"field": "updated_at", "headerName": "Updated", "width": 180},
                    ],
                    "rowData": [],
                    "domLayout": "autoHeight",
                }).classes("w-full")
                
                def load_jobs():
                    """Load jobs from database."""
                    try:
                        db = SessionLocal()
                        jobs = db.query(Job).order_by(Job.created_at.desc()).all()
                        
                        # Calculate stats
                        total = len(jobs)
                        pending = sum(1 for job in jobs if job.status == "pending")
                        completed = sum(1 for job in jobs if job.status == "completed")
                        failed = sum(1 for job in jobs if job.status == "failed")
                        
                        stats_labels["total"].set_text(str(total))
                        stats_labels["pending"].set_text(str(pending))
                        stats_labels["completed"].set_text(str(completed))
                        stats_labels["failed"].set_text(str(failed))
                        
                        rows = []
                        for job in jobs:
                            rows.append({
                                "id": str(job.id),
                                "project_name": getattr(job, 'project', {}).name if hasattr(job, 'project') else f"Project {job.project_id}",
                                "task_name": job.task_name or "N/A",
                                "status": job.status,
                                "created_at": format_date(job.created_at),
                                "updated_at": format_date(job.updated_at),
                            })
                        
                        jobs_table.options["rowData"] = rows
                        jobs_table.update()
                        db.close()
                    except Exception as e:
                        print(f"Error loading jobs: {e}")
                
                load_jobs()
                ui.timer(3.0, load_jobs)
