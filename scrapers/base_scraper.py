import requests
import time
import logging
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

class BaseScraper:
    """Base class for all scrapers with common functionality"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.delay = 1  # Delay between requests in seconds
    
    def get_page(self, url, timeout=10):
        """
        Fetch a web page and return BeautifulSoup object
        """
        try:
            time.sleep(self.delay)  # Be respectful to the server
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logging.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def get_absolute_url(self, base_url, relative_url):
        """Convert relative URL to absolute URL"""
        return urljoin(base_url, relative_url)
    
    def clean_text(self, text):
        """Clean and normalize text content"""
        if not text:
            return ""
        return ' '.join(text.strip().split())
    
    def extract_text_content(self, soup, selector):
        """Extract text content using CSS selector"""
        elements = soup.select(selector)
        return [self.clean_text(elem.get_text()) for elem in elements if elem.get_text().strip()]
    
    def is_shopify_store(self, soup):
        """Check if the website is a Shopify store"""
        # Check for Shopify-specific meta tags or script references
        shopify_indicators = [
            'shopify',
            'Shopify.theme',
            'shop.myshopify.com',
            'cdn.shopify.com'
        ]
        
        # Check meta tags
        meta_tags = soup.find_all('meta')
        for tag in meta_tags:
            content = str(tag)
            if any(indicator.lower() in content.lower() for indicator in shopify_indicators):
                return True
        
        # Check script tags
        script_tags = soup.find_all('script')
        for script in script_tags:
            src = script.get('src', '')
            content = script.get_text()
            if any(indicator.lower() in (src + content).lower() for indicator in shopify_indicators):
                return True
        
        return False
