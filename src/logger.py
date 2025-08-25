"""
Logging configuration and setup for the Voice Assistant.
Provides centralized logging functionality with proper formatting.
"""

import logging
import sys
from typing import Optional
from config import LOG_FILENAME, LOG_LEVEL, LOG_FORMAT


class AssistantLogger:
    """Centralized logging manager for the Voice Assistant."""
    
    def __init__(self, name: str = "assistant"):
        self.name = name
        self.logger: Optional[logging.Logger] = None
        self._setup_logging()
    
    def _setup_logging(self) -> None:
        """Configure logging with file and console handlers."""
        # Clear any existing handlers
        logging.getLogger().handlers = []
        logging.getLogger().addHandler(logging.NullHandler())
        
        # Create logger
        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(getattr(logging, LOG_LEVEL))
        self.logger.handlers = []
        self.logger.propagate = False
        
        # Create formatter
        formatter = logging.Formatter(LOG_FORMAT)
        
        # File handler
        try:
            file_handler = logging.FileHandler(LOG_FILENAME, mode="w", encoding="utf-8")
            file_handler.setFormatter(formatter)
            file_handler.setLevel(logging.DEBUG)
            self.logger.addHandler(file_handler)
        except Exception as e:
            print(f"⚠️ Warning: Could not create log file {LOG_FILENAME}: {e}")
        
        # Console handler for errors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(logging.ERROR)
        self.logger.addHandler(console_handler)
    
    def get_logger(self) -> logging.Logger:
        """Get the configured logger instance."""
        if self.logger is None:
            self._setup_logging()
        return self.logger
    
    def debug(self, message: str) -> None:
        """Log debug message."""
        if self.logger:
            self.logger.debug(message)
    
    def info(self, message: str) -> None:
        """Log info message."""
        if self.logger:
            self.logger.info(message)
    
    def warning(self, message: str) -> None:
        """Log warning message."""
        if self.logger:
            self.logger.warning(message)
    
    def error(self, message: str) -> None:
        """Log error message."""
        if self.logger:
            self.logger.error(message)
    
    def critical(self, message: str) -> None:
        """Log critical message."""
        if self.logger:
            self.logger.critical(message)


# Global logger instance
assistant_logger = AssistantLogger()

# Convenience functions
def get_logger() -> logging.Logger:
    """Get the global assistant logger."""
    return assistant_logger.get_logger()

def log_debug(message: str) -> None:
    """Log debug message using global logger."""
    assistant_logger.debug(message)

def log_info(message: str) -> None:
    """Log info message using global logger."""
    assistant_logger.info(message)

def log_warning(message: str) -> None:
    """Log warning message using global logger."""
    assistant_logger.warning(message)

def log_error(message: str) -> None:
    """Log error message using global logger."""
    assistant_logger.error(message)

def log_critical(message: str) -> None:
    """Log critical message using global logger."""
    assistant_logger.critical(message)