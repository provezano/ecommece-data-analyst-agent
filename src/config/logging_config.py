"""
Centralized logging configuration using loguru.

This module provides a clean, centralized way to configure logging for the entire
ecommerce analytics crew application. It follows clean architecture principles by
separating logging concerns from business logic.
"""

import sys
import os
from typing import Optional, Union, Dict, Any
from pathlib import Path
from loguru import logger


class LoggingConfig:
    """
    Centralized logging configuration class using loguru.
    
    This class provides a clean interface for configuring logging across the entire
    application with consistent formatting, log levels, and output destinations.
    """
    
    CONSOLE_FORMAT = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    SIMPLE_FORMAT = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<level>{message}</level>"
    )
    
    FILE_FORMAT = (
        "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
        "{level: <8} | "
        "{name}:{function}:{line} | "
        "{message}"
    )
    
    def __init__(self):
        """Initialize the logging configuration."""
        self._is_configured = False
        self._current_config = {}
    
    @classmethod
    def configure(
        cls,
        level: str = "INFO",
        enable_console: bool = True,
        enable_file: bool = False,
        file_path: Optional[Union[str, Path]] = None,
        format_type: str = "console",
        suppress_third_party: bool = True,
        custom_config: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Configure loguru logging for the application.
        
        Args:
            level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            enable_console: Whether to enable console logging
            enable_file: Whether to enable file logging
            file_path: Path to log file (if file logging enabled)
            format_type: Format type ('console', 'simple', 'file')
            suppress_third_party: Whether to suppress third-party library logs
            custom_config: Custom configuration dictionary for advanced use cases
        """
        instance = cls()
        instance._configure_logging(
            level=level,
            enable_console=enable_console,
            enable_file=enable_file,
            file_path=file_path,
            format_type=format_type,
            suppress_third_party=suppress_third_party,
            custom_config=custom_config
        )
    
    def _configure_logging(
        self,
        level: str = "INFO",
        enable_console: bool = True,
        enable_file: bool = False,
        file_path: Optional[Union[str, Path]] = None,
        format_type: str = "console",
        suppress_third_party: bool = True,
        custom_config: Optional[Dict[str, Any]] = None
    ) -> None:
        """Internal method to configure logging."""
        
        self._current_config = {
            "level": level,
            "enable_console": enable_console,
            "enable_file": enable_file,
            "file_path": file_path,
            "format_type": format_type,
            "suppress_third_party": suppress_third_party,
            "custom_config": custom_config
        }
        
        logger.remove()
        
        log_format = self._get_format(format_type)
        
        if enable_console:
            logger.add(
                sys.stderr,
                format=log_format,
                level=level,
                colorize=True,
                backtrace=True,
                diagnose=True
            )
        
        if enable_file:
            if not file_path:
                log_dir = Path("logs")
                log_dir.mkdir(exist_ok=True)
                file_path = log_dir / "ecommerce_analytics.log"
            
            logger.add(
                str(file_path),
                format=self.FILE_FORMAT,
                level=level,
                rotation="10 MB",
                retention="30 days",
                compression="zip",
                backtrace=True,
                diagnose=True
            )
        
        if suppress_third_party:
            self._suppress_third_party_logs()
        
        if custom_config:
            self._apply_custom_config(custom_config)
        
        self._is_configured = True
        logger.info(f"Logging configured - Level: {level}, Console: {enable_console}, File: {enable_file}")
    
    def _get_format(self, format_type: str) -> str:
        """Get the appropriate log format based on type."""
        format_map = {
            "console": self.CONSOLE_FORMAT,
            "simple": self.SIMPLE_FORMAT,
            "file": self.FILE_FORMAT
        }
        return format_map.get(format_type, self.CONSOLE_FORMAT)
    
    def _suppress_third_party_logs(self) -> None:
        """Suppress verbose logs from third-party libraries."""
        third_party_loggers = [
            "httpx",
            "httpcore", 
            "crewai",
            "matplotlib",
            "PIL",
            "urllib3",
            "requests",
            "asyncio",
            "concurrent.futures"
        ]
        
        import logging
        for logger_name in third_party_loggers:
            logging.getLogger(logger_name).setLevel(logging.WARNING)
    
    def _apply_custom_config(self, custom_config: Dict[str, Any]) -> None:
        """Apply custom configuration options."""
        for key, value in custom_config.items():
            if key == "add_handler":
                logger.add(**value)
            elif key == "intercept":
                import logging
                logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    
    @classmethod
    def disable_logging(cls) -> None:
        """Disable all logging output."""
        logger.remove()
        logger.add(lambda _: None)  # No-op handler
    
    @classmethod
    def get_logger(cls, name: Optional[str] = None) -> logger:
        """
        Get a logger instance.
        
        Args:
            name: Optional name for the logger (for context)
            
        Returns:
            loguru logger instance
        """
        if name:
            return logger.bind(name=name)
        return logger
    
    @property
    def is_configured(self) -> bool:
        """Check if logging has been configured."""
        return self._is_configured
    
    @property
    def current_config(self) -> Dict[str, Any]:
        """Get the current logging configuration."""
        return self._current_config.copy()


class InterceptHandler:
    """
    Intercept standard logging calls and redirect them to loguru.
    
    This handler allows third-party libraries using standard logging
    to have their logs processed by loguru.
    """
    
    def emit(self, record) -> None:
        """Emit a log record through loguru."""
        import logging
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        
        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1
        
        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


# Convenience functions for common configurations

def configure_development_logging(level: str = "DEBUG") -> None:
    """Configure logging for development environment."""
    LoggingConfig.configure(
        level=level,
        enable_console=True,
        enable_file=True,
        format_type="console",
        suppress_third_party=True
    )

def configure_production_logging(level: str = "INFO") -> None:
    """Configure logging for production environment."""
    LoggingConfig.configure(
        level=level,
        enable_console=True,
        enable_file=True,
        format_type="simple",
        suppress_third_party=True
    )

def configure_streamlit_logging(level: str = "INFO") -> None:
    """Configure logging optimized for Streamlit applications."""
    LoggingConfig.configure(
        level=level,
        enable_console=True,
        enable_file=False,
        format_type="simple",
        suppress_third_party=True
    )

def configure_testing_logging() -> None:
    """Configure minimal logging for testing."""
    LoggingConfig.configure(
        level="ERROR",
        enable_console=False,
        enable_file=False,
        suppress_third_party=True
    )

def disable_all_logging() -> None:
    """Disable all logging output."""
    LoggingConfig.disable_logging()

def get_logger(name: Optional[str] = None):
    """Get a logger instance with optional name binding."""
    return LoggingConfig.get_logger(name)


# Export the main logger for convenience
__all__ = [
    "LoggingConfig",
    "configure_development_logging",
    "configure_production_logging", 
    "configure_streamlit_logging",
    "configure_testing_logging",
    "disable_all_logging",
    "get_logger",
    "logger"
]

from loguru import logger
