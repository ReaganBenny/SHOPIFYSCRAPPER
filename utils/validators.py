import re
from urllib.parse import urlparse

def validate_shopify_url(url):
    """
    Validate if the provided URL is a valid Shopify store URL
    Returns (is_valid, error_message)
    """
    if not url:
        return False, "URL cannot be empty"
    
    # Add protocol if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    try:
        parsed = urlparse(url)
        
        # Check if URL has a valid structure
        if not parsed.netloc:
            return False, "Invalid URL format"
        
        # Check for common invalid characters
        domain = parsed.netloc.lower()
        if not re.match(r'^[a-zA-Z0-9.-]+$', domain):
            return False, "Invalid domain format"
        
        # Check if it's a localhost or IP address (for testing purposes, allow localhost)
        if domain in ['localhost', '127.0.0.1'] or domain.startswith('192.168.'):
            return True, None  # Allow for testing
        
        # Check if domain has at least one dot (valid domain structure)
        if '.' not in domain:
            return False, "Invalid domain structure"
        
        # Check for minimum domain length
        if len(domain) < 4:
            return False, "Domain too short"
        
        return True, None
        
    except Exception as e:
        return False, f"Invalid URL: {str(e)}"

def is_shopify_domain(url):
    """
    Check if URL appears to be a Shopify domain
    This is a hint, not a strict requirement
    """
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Common Shopify domain patterns
        shopify_patterns = [
            'myshopify.com',
            'shopifypreview.com'
        ]
        
        return any(pattern in domain for pattern in shopify_patterns)
        
    except:
        return False
