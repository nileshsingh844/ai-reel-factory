"""NiceGUI Application Setup."""

import os
from pathlib import Path
from nicegui import ui
from .utils import add_global_styles

# Path to the directory where reels are stored
# This should match the 'HOT_PATH' in your settings
REELS_DIR = Path(os.environ.get("REEL_PROJECT_STORAGE_HOT", "/home/nilesh/Desktop/reel_project/storage/hot"))

def setup_ui():
    """Setup the NiceGUI application."""
    
    # Redirect root to projects page
    @ui.page('/')
    def index():
        # Add styles on first page load
        add_global_styles()
        ui.navigate.to('/projects')

# This will be called from main.py
setup_ui()
