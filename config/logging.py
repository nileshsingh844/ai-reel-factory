import logging
import sys
from logging import Formatter, StreamHandler
from logging.handlers import TimedRotatingFileHandler

from .settings import settings

def setup_logging():
    """Sets up the application's logging configuration."""
    
    # Root logger
    logger = logging.getLogger()
    logger.setLevel(settings.app.LOG_LEVEL)

    # Console handler
    console_handler = StreamHandler(sys.stdout)
    console_handler.setFormatter(Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(console_handler)

    # File handler
    file_handler = TimedRotatingFileHandler("logs/app.log", when="midnight", backupCount=7)
    file_handler.setFormatter(Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(file_handler)

    logging.info("Logging configured.")
