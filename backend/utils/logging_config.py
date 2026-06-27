"""
Logging configuration for the Bullish Stock Scanner backend.

This module sets up logging with timestamp, level, and message formatting.
Provides both file and console handlers for comprehensive logging.

Requirement References: 10.1, 10.2, 10.3, 10.4
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logging(
    log_level: str = "INFO",
    log_file: str = "scanner.log",
    log_dir: Optional[str] = None
) -> logging.Logger:
    """
    Configure logging with file and console handlers.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Name of the log file
        log_dir: Directory for log files (defaults to current directory)
    
    Returns:
        Configured logger instance
    """
    # Create log directory if specified
    if log_dir:
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)
        full_log_path = log_path / log_file
    else:
        full_log_path = Path(log_file)
    
    # Configure logging format with timestamp, level, and message
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Convert log level string to logging constant
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(log_format, datefmt=date_format)
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    
    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Create file handler
    file_handler = logging.FileHandler(full_log_path, mode='a', encoding='utf-8')
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Create and return logger for this module
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured: level={log_level}, file={full_log_path}")
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module.
    
    Args:
        name: Name of the module (typically __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


# Initialize logging when module is imported
# This can be called from main.py with custom configuration
if __name__ != "__main__":
    # Default setup for import
    setup_logging()
