import time
from functools import lru_cache, wraps
from typing import Any, Callable
import logging
from concurrent.futures import ThreadPoolExecutor
import asyncio

# Configure performance logging
performance_logger = logging.getLogger('performance')
performance_logger.setLevel(logging.INFO)

class PerformanceMonitor:
    def __init__(self):
        self.response_times = []
        self.error_rates = []
        self.max_samples = 1000
    
    def record_response_time(self, endpoint: str, response_time: float):
        """Record response time for monitoring"""
        self.response_times.append({
            'endpoint': endpoint,
            'response_time': response_time,
            'timestamp': time.time()
        })
        
        # Keep only recent samples
        if len(self.response_times) > self.max_samples:
            self.response_times = self.response_times[-self.max_samples:]
    
    def get_performance_stats(self):
        """Get performance statistics"""
        if not self.response_times:
            return {"average_response_time": 0, "total_requests": 0}
        
        recent_times = [rt['response_time'] for rt in self.response_times[-100:]]  # Last 100 requests
        avg_time = sum(recent_times) / len(recent_times)
        
        return {
            "average_response_time": round(avg_time, 3),
            "total_requests": len(self.response_times),
            "performance_level": "excellent" if avg_time < 0.1 else "good" if avg_time < 0.5 else "needs_improvement"
        }

# Global performance monitor instance
performance_monitor = PerformanceMonitor()

def timing_decorator(func: Callable) -> Callable:
    """Decorator to measure function execution time"""
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            return result
        finally:
            end_time = time.time()
            execution_time = end_time - start_time
            performance_monitor.record_response_time(func.__name__, execution_time)
            performance_logger.info(f"Function {func.__name__} executed in {execution_time:.3f}s")
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            end_time = time.time()
            execution_time = end_time - start_time
            performance_monitor.record_response_time(func.__name__, execution_time)
            performance_logger.info(f"Function {func.__name__} executed in {execution_time:.3f}s")
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

@lru_cache(maxsize=500)
def cached_condition_analysis(notes: str) -> dict:
    """Cache condition analysis results for identical notes"""
    # Simulate analysis processing
    time.sleep(0.01)  # Simulate processing time
    return {"processed": True, "notes_length": len(notes)}

class ConnectionPool:
    """Simplified connection pool for demonstration"""
    def __init__(self, max_connections=10):
        self.max_connections = max_connections
        self.active_connections = 0
    
    def acquire_connection(self):
        if self.active_connections >= self.max_connections:
            raise Exception("Connection pool exhausted")
        self.active_connections += 1
        return f"connection_{self.active_connections}"
    
    def release_connection(self, connection):
        self.active_connections -= 1

# Global connection pool
db_connection_pool = ConnectionPool()

async def process_image_batch(image_paths: list) -> list:
    """Process multiple images concurrently"""
    async def process_single_image(image_path):
        # Simulate image processing
        await asyncio.sleep(0.1)
        return {"path": image_path, "processed": True, "size": "1024x1024"}
    
    # Process images concurrently
    tasks = [process_single_image(path) for path in image_paths]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results

def optimize_memory_usage(data: list) -> list:
    """Optimize memory usage by cleaning up large data structures"""
    optimized_data = []
    for item in data:
        # Remove unnecessary fields for memory optimization
        optimized_item = {
            'file_id': item.get('file_id'),
            'detected_condition': item.get('detected_condition'),
            'timestamp': item.get('timestamp')
        }
        optimized_data.append(optimized_item)
    return optimized_data

class ResponseCache:
    """Simple response caching mechanism"""
    def __init__(self, ttl=300):  # 5 minutes TTL
        self.cache = {}
        self.ttl = ttl
    
    def get(self, key: str) -> Any:
        if key in self.cache:
            data, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return data
            else:
                del self.cache[key]  # Expired
        return None
    
    def set(self, key: str, data: Any):
        self.cache[key] = (data, time.time())
        
        # Simple cache cleanup (in production use proper cache implementation)
        if len(self.cache) > 1000:
            # Remove oldest entries
            oldest_keys = sorted(self.cache.keys(), 
                               key=lambda k: self.cache[k][1])[:100]
            for old_key in oldest_keys:
                del self.cache[old_key]

# Global response cache
response_cache = ResponseCache()

# Performance endpoints (to be integrated with main FastAPI app)
def get_performance_endpoints():
    """Return performance-related endpoint handlers"""
    from fastapi import APIRouter
    router = APIRouter(prefix="/performance", tags=["performance"])
    
    @router.get("/stats")
    async def get_performance_stats():
        return performance_monitor.get_performance_stats()
    
    @router.get("/cache/info")
    async def get_cache_info():
        return {
            "cache_size": len(response_cache.cache),
            "cache_ttl": response_cache.ttl
        }
    
    @router.post("/cache/clear")
    async def clear_cache():
        response_cache.cache.clear()
        cached_condition_analysis.cache_clear()
        return {"message": "Cache cleared successfully"}
    
    return router