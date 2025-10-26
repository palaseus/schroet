"""
Logger Module for Layer 1 Core Engine

This module provides structured logging capabilities for the Meta Automation AI system.
It configures Python's logging module with both file and console handlers,
ensuring comprehensive logging of all system operations.

Key Features:
- File and console logging with timestamps
- Configurable log levels and formats
- Structured log messages for automation
- Error handling and graceful fallbacks
- Clean API for Layer 2 integration
"""

import logging
import os
import sys
from datetime import datetime
from typing import Optional, Dict, Any


def setup_logger(name: str, log_file: str, level: int = logging.INFO) -> logging.Logger:
    """
    Set up a logger with both file and console handlers.
    
    Args:
        name (str): Name of the logger (typically module name)
        log_file (str): Path to the log file
        level (int): Logging level (default: logging.INFO)
        
    Returns:
        logging.Logger: Configured logger instance
        
    Note:
        Creates the log directory if it doesn't exist.
        Falls back gracefully if file logging fails.
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid adding multiple handlers if logger already exists
    if logger.handlers:
        return logger
    
    # Create formatter with timestamp and detailed information
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (with error handling)
    try:
        # Ensure log directory exists
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
    except (OSError, PermissionError) as e:
        # Log the error to console but don't crash
        logger.warning(f"Failed to create file handler for {log_file}: {e}")
    
    return logger


class SystemLogger:
    """
    High-level logger class for the Meta Automation AI system.
    
    This class provides structured logging methods specifically designed
    for automation and AI system operations, with consistent formatting
    and error handling.
    """
    
    def __init__(self, log_file: str = "logs/layer1_core.log", level: int = logging.INFO):
        """
        Initialize the SystemLogger.
        
        Args:
            log_file (str): Path to the log file (default: "logs/layer1_core.log")
            level (int): Logging level (default: logging.INFO)
        """
        self.log_file = log_file
        self.level = level
        self.logger = setup_logger("Layer1Core", log_file, level)
        
        # Log initialization
        self.logger.info("SystemLogger initialized")
        self.logger.info(f"Log file: {os.path.abspath(log_file)}")
        self.logger.info(f"Log level: {logging.getLevelName(level)}")
    
    def log_execution_start(self, code_snippet: str, config: Dict[str, Any]):
        """
        Log the start of code execution.
        
        Args:
            code_snippet (str): Code being executed (truncated for readability)
            config (Dict[str, Any]): Execution configuration
        """
        # Truncate long code snippets for readability
        display_code = code_snippet[:100] + "..." if len(code_snippet) > 100 else code_snippet
        
        self.logger.info("=" * 60)
        self.logger.info("EXECUTION START")
        self.logger.info(f"Code: {display_code}")
        self.logger.info(f"Config: {config}")
        self.logger.info("=" * 60)
    
    def log_execution_result(self, result: Dict[str, Any]):
        """
        Log the result of code execution.
        
        Args:
            result (Dict[str, Any]): Execution result from SandboxExecutor
        """
        if result['success']:
            self.logger.info("EXECUTION SUCCESS")
            self.logger.info(f"Execution time: {result['execution_time']:.3f}s")
            if result['output']:
                self.logger.info(f"Output: {result['output'][:200]}{'...' if len(result['output']) > 200 else ''}")
        else:
            self.logger.error("EXECUTION FAILED")
            self.logger.error(f"Exit code: {result['exit_code']}")
            self.logger.error(f"Execution time: {result['execution_time']:.3f}s")
            if result['timeout_occurred']:
                self.logger.error("Reason: TIMEOUT")
            if result['error']:
                self.logger.error(f"Error: {result['error'][:300]}{'...' if len(result['error']) > 300 else ''}")
        
        self.logger.info("-" * 60)
    
    def log_system_event(self, event_type: str, message: str, details: Optional[Dict[str, Any]] = None):
        """
        Log system events with structured information.
        
        Args:
            event_type (str): Type of event (e.g., "INIT", "ERROR", "CONFIG_CHANGE")
            message (str): Event message
            details (Dict[str, Any], optional): Additional event details
        """
        self.logger.info(f"SYSTEM_EVENT: {event_type}")
        self.logger.info(f"Message: {message}")
        if details:
            self.logger.info(f"Details: {details}")
    
    def log_error(self, error_type: str, message: str, exception: Optional[Exception] = None):
        """
        Log errors with detailed information.
        
        Args:
            error_type (str): Type of error (e.g., "SANDBOX_ERROR", "RESOURCE_ERROR")
            message (str): Error message
            exception (Exception, optional): Exception object for traceback
        """
        self.logger.error(f"ERROR: {error_type}")
        self.logger.error(f"Message: {message}")
        if exception:
            self.logger.error(f"Exception: {type(exception).__name__}: {str(exception)}")
            # Log traceback at debug level to avoid cluttering logs
            self.logger.debug("Traceback:", exc_info=True)
    
    def log_performance_metrics(self, metrics: Dict[str, Any]):
        """
        Log performance metrics for monitoring.
        
        Args:
            metrics (Dict[str, Any]): Performance metrics dictionary
        """
        self.logger.info("PERFORMANCE_METRICS")
        for key, value in metrics.items():
            self.logger.info(f"{key}: {value}")
    
    def get_logger(self) -> logging.Logger:
        """
        Get the underlying logger instance for advanced usage.
        
        Returns:
            logging.Logger: The configured logger instance
        """
        return self.logger
    
    def set_level(self, level: int):
        """
        Change the logging level dynamically.
        
        Args:
            level (int): New logging level
        """
        self.level = level
        self.logger.setLevel(level)
        for handler in self.logger.handlers:
            handler.setLevel(level)
        
        self.logger.info(f"Log level changed to: {logging.getLevelName(level)}")
    
    def get_log_info(self) -> Dict[str, Any]:
        """
        Get information about the current logging configuration.
        
        Returns:
            Dict[str, Any]: Logging configuration information
        """
        return {
            'log_file': self.log_file,
            'log_level': logging.getLevelName(self.level),
            'handlers_count': len(self.logger.handlers),
            'logger_name': self.logger.name
        }
