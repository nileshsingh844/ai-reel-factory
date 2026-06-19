"""NiceGUI Application Setup."""

import os
from pathlib import Path
from nicegui import ui
from .dashboard import setup_dashboard
from .utils import add_global_styles

# Path to the directory where reels are stored
# This should match the 'HOT_PATH' in your settings
REELS_DIR = Path(os.environ.get("REEL_PROJECT_STORAGE_HOT", "/home/nilesh/Desktop/reel_project/storage/hot"))

def setup_ui():
    """Setup the NiceGUI application."""
    
    # Add global styles
    add_global_styles()
    
    # Setup dashboard
    setup_dashboard()
    
    # Redirect root to projects page
    @ui.page('/')
    def index():
        ui.navigate.to('/projects')

# This will be called from main.py
setup_ui()
