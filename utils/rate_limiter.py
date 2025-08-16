import time
from collections import defaultdict

class RateLimiter:
    """Simple rate limiter to prevent overwhelming target websites"""
    
    def __init__(self, max_requests=5, time_window=60):
        """
        Initialize rate limiter
        max_requests: Maximum requests allowed per time window
        time_window: Time window in seconds
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = defaultdict(list)
    
    def is_allowed(self, identifier):
        """
        Check if request is allowed for the given identifier (URL/IP)
        Returns True if allowed, False if rate limited
        """
        current_time = time.time()
        request_times = self.requests[identifier]
        
        # Remove old requests outside the time window
        self.requests[identifier] = [
            req_time for req_time in request_times 
            if current_time - req_time < self.time_window
        ]
        
        # Check if we're within the rate limit
        if len(self.requests[identifier]) < self.max_requests:
            self.requests[identifier].append(current_time)
            return True
        
        return False
    
    def get_remaining_requests(self, identifier):
        """Get number of remaining requests for identifier"""
        current_time = time.time()
        request_times = self.requests[identifier]
        
        # Remove old requests
        recent_requests = [
            req_time for req_time in request_times 
            if current_time - req_time < self.time_window
        ]
        
        return max(0, self.max_requests - len(recent_requests))
    
    def get_reset_time(self, identifier):
        """Get time when rate limit resets for identifier"""
        current_time = time.time()
        request_times = self.requests[identifier]
        
        if not request_times:
            return 0
        
        oldest_request = min(request_times)
        reset_time = oldest_request + self.time_window
        
        return max(0, reset_time - current_time)
