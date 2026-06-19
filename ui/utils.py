"""Utility functions and styles for NiceGUI dashboard."""

from nicegui import ui
from typing import Callable, Optional
from datetime import datetime

# Global theme
COLORS = {
    "primary": "#1f2937",
    "secondary": "#3b82f6",
    "accent": "#8b5cf6",
    "success": "#10b981",
    "warning": "#f59e0b",
    "error": "#ef4444",
    "bg_light": "#f9fafb",
    "bg_dark": "#111827",
    "border": "#e5e7eb",
}

def add_global_styles() -> None:
    """Add global CSS styles."""
    ui.add_head_html(f"""
    <style>
        * {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
        }}
        body {{
            background-color: {COLORS['bg_light']};
            color: #1f2937;
        }}
        .sidebar {{
            background-color: {COLORS['primary']};
            color: white;
            height: 100vh;
            overflow-y: auto;
        }}
        .sidebar-item {{
            padding: 12px 16px;
            cursor: pointer;
            border-left: 3px solid transparent;
            transition: all 0.2s;
        }}
        .sidebar-item:hover {{
            background-color: rgba(255, 255, 255, 0.1);
        }}
        .sidebar-item.active {{
            background-color: {COLORS['secondary']};
            border-left-color: {COLORS['secondary']};
        }}
        .dashboard-card {{
            border-radius: 8px;
            border: 1px solid {COLORS['border']};
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }}
        .dashboard-header {{
            background-color: white;
            border-bottom: 1px solid {COLORS['border']};
            padding: 12px 24px;
        }}
        .status-badge {{
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }}
        .status-created {{ background-color: #dbeafe; color: #1e40af; }}
        .status-pending {{ background-color: #fef3c7; color: #92400e; }}
        .status-in-progress {{ background-color: #dbeafe; color: #1e40af; }}
        .status-completed {{ background-color: #dcfce7; color: #166534; }}
        .status-failed {{ background-color: #fee2e2; color: #991b1b; }}
        .q-table {{
            background-color: white;
            border-radius: 8px;
        }}
        .q-field__native, .q-field__input {{
            font-size: 14px;
        }}
    </style>
    """)

def create_header(title: str) -> None:
    """Create a standard page header."""
    with ui.header().classes("dashboard-header sticky"):
        ui.label(title).classes("text-2xl font-bold")

def status_badge(status: str) -> ui.element:
    """Create a status badge."""
    status_lower = status.lower().replace(" ", "_")
    badge = ui.label(status).classes(f"status-badge status-{status_lower}")
    return badge

def format_date(date: Optional[datetime]) -> str:
    """Format a datetime object as a readable string."""
    if date is None:
        return "N/A"
    if isinstance(date, str):
        return date
    return date.strftime("%b %d, %Y %H:%M")

def navigate_to(page_path: str) -> Callable:
    """Create a navigation callback."""
    def _navigate():
        ui.navigate.to(page_path)
    return _navigate
