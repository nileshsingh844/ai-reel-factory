"""Assets page - manage project assets (videos, audio, captions)."""

from nicegui import ui
from db.database import SessionLocal
from models.models import VideoAsset, AudioAsset, CaptionAsset
from ui.utils import create_header, format_date, COLORS

@ui.page('/assets')
def assets_page():
    """Assets management page."""
    
    create_header("Assets")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        
        # --- Assets Tabs ---
        with ui.tabs().classes("w-full") as tabs:
            video_tab = ui.tab("Videos")
            audio_tab = ui.tab("Audio")
            caption_tab = ui.tab("Captions")
        
        with ui.tab_panels(tabs, value=video_tab).classes("w-full"):
            
            # --- Videos Tab ---
            with ui.tab_panel(video_tab):
                with ui.card().classes("w-full dashboard-card"):
                    with ui.column().classes("gap-4 p-6"):
                        ui.label("Video Assets").classes("text-lg font-semibold")
                        
                        videos_table = ui.aggrid({
                            "columnDefs": [
                                {"field": "id", "headerName": "ID", "width": 100},
                                {"field": "project_name", "headerName": "Project", "flex": 1},
                                {"field": "source_url", "headerName": "Source", "flex": 1},
                                {"field": "storage_path", "headerName": "Storage Path", "flex": 1},
                                {"field": "created_at", "headerName": "Created", "width": 180},
                            ],
                            "rowData": [],
                            "domLayout": "autoHeight",
                        }).classes("w-full")
                        
                        def load_videos():
                            """Load video assets from database."""
                            try:
                                db = SessionLocal()
                                videos = db.query(VideoAsset).order_by(VideoAsset.created_at.desc()).all()
                                
                                rows = []
                                for video in videos:
                                    rows.append({
                                        "id": str(video.id),
                                        "project_name": getattr(video, 'project', {}).name if hasattr(video, 'project') else f"Project {video.project_id}",
                                        "source_url": video.source_url or "N/A",
                                        "storage_path": video.storage_path or "N/A",
                                        "created_at": format_date(video.created_at),
                                    })
                                
                                videos_table.options["rowData"] = rows
                                videos_table.update()
                                db.close()
                            except Exception as e:
                                print(f"Error loading videos: {e}")
                        
                        load_videos()
                        ui.timer(5.0, load_videos)
            
            # --- Audio Tab ---
            with ui.tab_panel(audio_tab):
                with ui.card().classes("w-full dashboard-card"):
                    with ui.column().classes("gap-4 p-6"):
                        ui.label("Audio Assets").classes("text-lg font-semibold")
                        
                        audio_table = ui.aggrid({
                            "columnDefs": [
                                {"field": "id", "headerName": "ID", "width": 100},
                                {"field": "project_name", "headerName": "Project", "flex": 1},
                                {"field": "source_text", "headerName": "Text", "flex": 1},
                                {"field": "storage_path", "headerName": "Storage Path", "flex": 1},
                                {"field": "created_at", "headerName": "Created", "width": 180},
                            ],
                            "rowData": [],
                            "domLayout": "autoHeight",
                        }).classes("w-full")
                        
                        def load_audio():
                            """Load audio assets from database."""
                            try:
                                db = SessionLocal()
                                audio = db.query(AudioAsset).order_by(AudioAsset.created_at.desc()).all()
                                
                                rows = []
                                for aud in audio:
                                    rows.append({
                                        "id": str(aud.id),
                                        "project_name": getattr(aud, 'project', {}).name if hasattr(aud, 'project') else f"Project {aud.project_id}",
                                        "source_text": (aud.source_text or "")[:50] + "..." if aud.source_text and len(aud.source_text) > 50 else aud.source_text or "N/A",
                                        "storage_path": aud.storage_path or "N/A",
                                        "created_at": format_date(aud.created_at),
                                    })
                                
                                audio_table.options["rowData"] = rows
                                audio_table.update()
                                db.close()
                            except Exception as e:
                                print(f"Error loading audio: {e}")
                        
                        load_audio()
                        ui.timer(5.0, load_audio)
            
            # --- Captions Tab ---
            with ui.tab_panel(caption_tab):
                with ui.card().classes("w-full dashboard-card"):
                    with ui.column().classes("gap-4 p-6"):
                        ui.label("Caption Assets").classes("text-lg font-semibold")
                        
                        caption_table = ui.aggrid({
                            "columnDefs": [
                                {"field": "id", "headerName": "ID", "width": 100},
                                {"field": "project_name", "headerName": "Project", "flex": 1},
                                {"field": "storage_path", "headerName": "Storage Path", "flex": 1},
                                {"field": "created_at", "headerName": "Created", "width": 180},
                            ],
                            "rowData": [],
                            "domLayout": "autoHeight",
                        }).classes("w-full")
                        
                        def load_captions():
                            """Load caption assets from database."""
                            try:
                                db = SessionLocal()
                                captions = db.query(CaptionAsset).order_by(CaptionAsset.created_at.desc()).all()
                                
                                rows = []
                                for caption in captions:
                                    rows.append({
                                        "id": str(caption.id),
                                        "project_name": getattr(caption, 'project', {}).name if hasattr(caption, 'project') else f"Project {caption.project_id}",
                                        "storage_path": caption.storage_path or "N/A",
                                        "created_at": format_date(caption.created_at),
                                    })
                                
                                caption_table.options["rowData"] = rows
                                caption_table.update()
                                db.close()
                            except Exception as e:
                                print(f"Error loading captions: {e}")
                        
                        load_captions()
                        ui.timer(5.0, load_captions)
