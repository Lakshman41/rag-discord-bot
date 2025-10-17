"""
Performance monitoring and optimization utilities
"""
import time
import asyncio
from typing import Dict, Any, List, Callable, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from functools import wraps

@dataclass
class PerformanceMetric:
    """Performance metric data structure"""
    name: str
    start_time: float
    end_time: float
    duration: float
    metadata: Dict[str, Any]

class PerformanceMonitor:
    """
    Advanced performance monitoring for Web3 RAG Bot
    """
    
    def __init__(self):
        self.metrics: List[PerformanceMetric] = []
        self.active_timers: Dict[str, float] = {}
        self.thresholds = {
            "rag_processing": 5.0,  # seconds
            "workflow_execution": 10.0,
            "discord_response": 2.0,
            "defi_analysis": 3.0
        }
    
    def start_timer(self, name: str, metadata: Dict[str, Any] = None) -> str:
        """Start a performance timer"""
        timer_id = f"{name}_{int(time.time() * 1000)}"
        self.active_timers[timer_id] = time.time()
        
        if metadata:
            self.active_timers[f"{timer_id}_metadata"] = metadata
        
        return timer_id
    
    def end_timer(self, timer_id: str) -> PerformanceMetric:
        """End a performance timer and return metric"""
        if timer_id not in self.active_timers:
            raise ValueError(f"Timer {timer_id} not found")
        
        start_time = self.active_timers[timer_id]
        end_time = time.time()
        duration = end_time - start_time
        
        # Extract metadata if available
        metadata = self.active_timers.get(f"{timer_id}_metadata", {})
        
        # Clean up timers
        del self.active_timers[timer_id]
        if f"{timer_id}_metadata" in self.active_timers:
            del self.active_timers[f"{timer_id}_metadata"]
        
        # Create metric
        metric = PerformanceMetric(
            name=timer_id.split('_')[0],
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            metadata=metadata
        )
        
        self.metrics.append(metric)
        return metric
    
    def measure_function(self, name: str = None):
        """Decorator to measure function performance"""
        def decorator(func: Callable):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                timer_name = name or func.__name__
                timer_id = self.start_timer(timer_name, {
                    "function": func.__name__,
                    "args_count": len(args),
                    "kwargs_count": len(kwargs)
                })
                
                try:
                    if asyncio.iscoroutinefunction(func):
                        result = await func(*args, **kwargs)
                    else:
                        result = func(*args, **kwargs)
                    
                    metric = self.end_timer(timer_id)
                    self._check_threshold(metric)
                    
                    return result
                except Exception as e:
                    metric = self.end_timer(timer_id)
                    metric.metadata["error"] = str(e)
                    self._check_threshold(metric)
                    raise
            
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                timer_name = name or func.__name__
                timer_id = self.start_timer(timer_name, {
                    "function": func.__name__,
                    "args_count": len(args),
                    "kwargs_count": len(kwargs)
                })
                
                try:
                    result = func(*args, **kwargs)
                    metric = self.end_timer(timer_id)
                    self._check_threshold(metric)
                    
                    return result
                except Exception as e:
                    metric = self.end_timer(timer_id)
                    metric.metadata["error"] = str(e)
                    self._check_threshold(metric)
                    raise
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        return decorator
    
    def _check_threshold(self, metric: PerformanceMetric):
        """Check if metric exceeds threshold"""
        threshold = self.thresholds.get(metric.name)
        if threshold and metric.duration > threshold:
            print(f"⚠️ Performance warning: {metric.name} took {metric.duration:.2f}s (threshold: {threshold}s)")
    
    def get_metrics_summary(self, last_hours: int = 24) -> Dict[str, Any]:
        """Get performance metrics summary"""
        cutoff_time = time.time() - (last_hours * 3600)
        recent_metrics = [m for m in self.metrics if m.start_time >= cutoff_time]
        
        if not recent_metrics:
            return {"message": "No metrics found for the specified period"}
        
        # Group by name
        grouped_metrics = {}
        for metric in recent_metrics:
            if metric.name not in grouped_metrics:
                grouped_metrics[metric.name] = []
            grouped_metrics[metric.name].append(metric)
        
        # Calculate statistics
        summary = {}
        for name, metrics in grouped_metrics.items():
            durations = [m.duration for m in metrics]
            error_count = sum(1 for m in metrics if "error" in m.metadata)
            
            summary[name] = {
                "count": len(metrics),
                "avg_duration": sum(durations) / len(durations),
                "min_duration": min(durations),
                "max_duration": max(durations),
                "error_count": error_count,
                "error_rate": error_count / len(metrics),
                "threshold": self.thresholds.get(name, "Not set")
            }
        
        return {
            "period_hours": last_hours,
            "total_metrics": len(recent_metrics),
            "metrics_by_name": summary,
            "overall_stats": {
                "total_errors": sum(1 for m in recent_metrics if "error" in m.metadata),
                "avg_duration": sum(m.duration for m in recent_metrics) / len(recent_metrics),
                "slowest_operation": max(recent_metrics, key=lambda m: m.duration).name
            }
        }
    
    def get_slow_operations(self, threshold_multiplier: float = 2.0) -> List[Dict[str, Any]]:
        """Get operations that are significantly slower than average"""
        slow_operations = []
        
        # Group by name
        grouped_metrics = {}
        for metric in self.metrics:
            if metric.name not in grouped_metrics:
                grouped_metrics[metric.name] = []
            grouped_metrics[metric.name].append(metric)
        
        for name, metrics in grouped_metrics.items():
            if len(metrics) < 2:  # Need at least 2 samples
                continue
            
            durations = [m.duration for m in metrics]
            avg_duration = sum(durations) / len(durations)
            threshold = avg_duration * threshold_multiplier
            
            slow_metrics = [m for m in metrics if m.duration > threshold]
            
            for metric in slow_metrics:
                slow_operations.append({
                    "name": metric.name,
                    "duration": metric.duration,
                    "avg_duration": avg_duration,
                    "threshold": threshold,
                    "excess": metric.duration - threshold,
                    "metadata": metric.metadata,
                    "timestamp": datetime.fromtimestamp(metric.start_time).isoformat()
                })
        
        return sorted(slow_operations, key=lambda x: x["excess"], reverse=True)
    
    def clear_old_metrics(self, hours: int = 24):
        """Clear metrics older than specified hours"""
        cutoff_time = time.time() - (hours * 3600)
        initial_count = len(self.metrics)
        
        self.metrics = [m for m in self.metrics if m.start_time >= cutoff_time]
        
        removed_count = initial_count - len(self.metrics)
        print(f"🧹 Cleared {removed_count} old metrics (older than {hours} hours)")
    
    def export_metrics(self, filepath: str) -> bool:
        """Export metrics to JSON file"""
        try:
            import json
            from pathlib import Path
            
            # Prepare export data
            export_data = {
                "export_timestamp": datetime.now().isoformat(),
                "total_metrics": len(self.metrics),
                "metrics": [
                    {
                        "name": m.name,
                        "start_time": m.start_time,
                        "end_time": m.end_time,
                        "duration": m.duration,
                        "metadata": m.metadata
                    }
                    for m in self.metrics
                ]
            }
            
            # Write to file
            Path(filepath).parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            print(f"📊 Metrics exported to {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to export metrics: {e}")
            return False

# Global performance monitor instance
performance_monitor = PerformanceMonitor()
