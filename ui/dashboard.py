"""Main dashboard layout with sidebar navigation."""

from nicegui import ui
from .utils import add_global_styles, COLORS

def setup_dashboard():
    """Setup the dashboard layout with sidebar navigation."""
    
    # Add global styles
    add_global_styles()
    
    # Create main layout
    with ui.row().classes("w-full h-screen no-wrap"):
        
        # --- Sidebar ---
        with ui.column().classes("sidebar w-64 h-screen overflow-auto sticky top-0"):
            
            # Logo
            with ui.row().classes("w-full p-4 items-center gap-2"):
                ui.icon("movie", size="lg", color="white")
                ui.label("Reel Factory").classes("text-white font-bold text-lg")
            
            ui.separator().classes("bg-gray-700")
            
            # Navigation items
            nav_items = [
                ("Projects", "playlist_add", "/projects"),
                ("Assets", "image", "/assets"),
                ("Jobs", "work", "/jobs"),
                ("Logs", "description", "/logs"),
                ("Settings", "settings", "/settings"),
            ]
            
            for label, icon, route in nav_items:
                def create_nav_click(r: str):
                    def nav_click():
                        ui.navigate.to(r)
                    return nav_click
                
                with ui.row().classes("sidebar-item"):
                    ui.icon(icon, size="lg").classes("text-white")
                    ui.button(
                        label,
                        on_click=create_nav_click(route)
                    ).classes("text-white").props("flat no-caps")
        
        # --- Main Content Area ---
        with ui.column().classes("flex-grow h-screen overflow-auto"):
            # Content will be inserted by individual pages
            pass

# Import all pages to register them with NiceGUI
from . import pages
