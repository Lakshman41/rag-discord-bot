"""
Advanced logging utilities for Web3 RAG Bot
"""
import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

class Web3Logger:
    """
    Advanced logger for Web3 RAG Bot
    """
    
    def __init__(self, name: str = "web3_rag_bot", log_level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Create logs directory
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)
        
        # Setup handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup logging handlers"""
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # File handler for all logs
        file_handler = logging.FileHandler(
            self.logs_dir / "web3_rag_bot.log",
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # Error file handler
        error_handler = logging.FileHandler(
            self.logs_dir / "errors.log",
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        
        # Web3 specific handler
        web3_handler = logging.FileHandler(
            self.logs_dir / "web3_activities.log",
            encoding='utf-8'
        )
        web3_handler.setLevel(logging.INFO)
        
        # Formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        
        simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        
        # Apply formatters
        console_handler.setFormatter(simple_formatter)
        file_handler.setFormatter(detailed_formatter)
        error_handler.setFormatter(detailed_formatter)
        web3_handler.setFormatter(simple_formatter)
        
        # Add handlers
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(error_handler)
        self.logger.addHandler(web3_handler)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message"""
        self.logger.error(message, extra=kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self.logger.debug(message, extra=kwargs)
    
    def log_web3_activity(self, activity: str, data: Dict[str, Any]):
        """Log Web3-specific activity"""
        web3_logger = logging.getLogger("web3_activities")
        web3_logger.info(f"{activity}: {json.dumps(data, default=str)}")
    
    def log_user_interaction(self, user_id: str, message: str, response: str, 
                           processing_time: float, **metadata):
        """Log user interaction"""
        interaction_data = {
            "user_id": user_id,
            "message": message,
            "response": response,
            "processing_time": processing_time,
            "timestamp": datetime.now().isoformat(),
            **metadata
        }
        
        self.log_web3_activity("user_interaction", interaction_data)
    
    def log_workflow_execution(self, workflow_name: str, status: str, 
                             execution_time: float, **metadata):
        """Log workflow execution"""
        workflow_data = {
            "workflow_name": workflow_name,
            "status": status,
            "execution_time": execution_time,
            "timestamp": datetime.now().isoformat(),
            **metadata
        }
        
        self.log_web3_activity("workflow_execution", workflow_data)
    
    def log_error(self, error_type: str, error_message: str, 
                 context: Dict[str, Any], **metadata):
        """Log error with context"""
        error_data = {
            "error_type": error_type,
            "error_message": error_message,
            "context": context,
            "timestamp": datetime.now().isoformat(),
            **metadata
        }
        
        self.log_web3_activity("error", error_data)
        self.error(f"{error_type}: {error_message}", extra=error_data)
    
    def log_performance_metrics(self, metrics: Dict[str, Any]):
        """Log performance metrics"""
        self.log_web3_activity("performance_metrics", metrics)
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Get logging statistics"""
        log_files = list(self.logs_dir.glob("*.log"))
        
        stats = {
            "log_files": len(log_files),
            "logs_directory": str(self.logs_dir),
            "total_size_mb": sum(f.stat().st_size for f in log_files) / (1024 * 1024),
            "files": [
                {
                    "name": f.name,
                    "size_mb": f.stat().st_size / (1024 * 1024),
                    "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
                }
                for f in log_files
            ]
        }
        
        return stats

# Global logger instance
logger = Web3Logger()
