"""Logging configuration using loguru."""

import sys
from pathlib import Path
from loguru import logger

from .config import settings


def setup_logger():
    """Configure loguru logger."""
    # Remove default handler
    logger.remove()
    
    # Console handler with color
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.logging.level,
        colorize=True,
    )
    
    # File handler with rotation
    log_file = settings.logging.log_dir / "app.log"
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.logging.level,
        rotation=settings.logging.log_file_rotation,
        retention=settings.logging.log_file_retention,
        compression="zip",
        backtrace=True,
        diagnose=True,
    )
    
    # Error file handler
    error_log_file = settings.logging.log_dir / "error.log"
    logger.add(
        error_log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        rotation=settings.logging.log_file_rotation,
        retention=settings.logging.log_file_retention,
        compression="zip",
        backtrace=True,
        diagnose=True,
    )
    
    return logger


# Initialize logger
logger = setup_logger()

# Export configured logger
__all__ = ["logger"]




