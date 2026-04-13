import logging
import sys
from loguru import logger

# Remove default handlers to avoid duplicate logs
logger.remove()

# Add console handler with format
logger.add(
    sys.stderr,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    level="INFO",
)

# Add file handler to store logs
logger.add(
    "app.log",
    rotation="10MB",  # Rotate logs after 10MB
    retention="10 days",  # Keep logs for 10 days
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
)


