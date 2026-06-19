"""Main dashboard layout with sidebar navigation."""

from nicegui import ui
from .utils import add_global_styles, COLORS

# Import all pages to register them with NiceGUI
from . import pages
