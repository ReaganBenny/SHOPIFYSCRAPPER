import logging
from .base_scraper import BaseScraper

class PolicyScraper(BaseScraper):
    """Scraper for extracting policy information from Shopify stores"""
    
    def extract_privacy_policy(self, store_url):
        """Extract privacy policy content"""
        return self.extract_policy_content(store_url, 'privacy')
    
    def extract_return_policy(self, store_url):
        """Extract return/refund policy content"""
        return self.extract_policy_content(store_url, 'return')
    
    def extract_terms_of_service(self, store_url):
        """Extract terms of service content"""
        return self.extract_policy_content(store_url, 'terms')
    
    def extract_policy_content(self, store_url, policy_type):
        """Generic method to extract policy content"""
        try:
            # First, get the main page to look for policy links
            main_soup = self.get_page(store_url)
            if not main_soup:
                return ""
            
            # Define search terms for different policy types
            search_terms = {
                'privacy': ['privacy', 'privacy-policy', 'privacy_policy'],
                'return': ['return', 'refund', 'returns', 'return-policy', 'refund-policy'],
                'terms': ['terms', 'terms-of-service', 'terms-of-use', 'tos']
            }
            
            terms = search_terms.get(policy_type, [])
            policy_url = None
            
            # Look for policy links in footer and navigation
            all_links = main_soup.find_all('a', href=True)
            
            for link in all_links:
                href = link.get('href', '').lower()
                text = link.get_text().lower()
                
                for term in terms:
                    if term in href or term in text:
                        policy_url = self.get_absolute_url(store_url, link.get('href'))
                        break
                
                if policy_url:
                    break
            
            # If no specific link found, try common URL patterns
            if not policy_url:
                common_paths = {
                    'privacy': ['/pages/privacy-policy', '/privacy-policy', '/privacy'],
                    'return': ['/pages/return-policy', '/pages/refund-policy', '/return-policy', '/refund-policy'],
                    'terms': ['/pages/terms-of-service', '/terms-of-service', '/terms']
                }
                
                paths = common_paths.get(policy_type, [])
                for path in paths:
                    test_url = f"{store_url.rstrip('/')}{path}"
                    test_soup = self.get_page(test_url)
                    if test_soup and self.has_substantial_content(test_soup):
                        policy_url = test_url
                        break
            
            # Extract content from policy page
            if policy_url:
                policy_soup = self.get_page(policy_url)
                if policy_soup:
                    return self.extract_policy_text(policy_soup)
            
            return ""
            
        except Exception as e:
            logging.error(f"Error extracting {policy_type} policy: {str(e)}")
            return ""
    
    def extract_policy_text(self, soup):
        """Extract clean text content from policy page"""
        # Try different content selectors
        content_selectors = [
            'main', '.main-content', '#main', '.content',
            '.page-content', '.rte', '.policy-content',
            '.text-content', '.shopify-policy__body'
        ]
        
        for selector in content_selectors:
            content_div = soup.select_one(selector)
            if content_div:
                # Remove script and style elements
                for script in content_div(["script", "style"]):
                    script.decompose()
                
                text = self.clean_text(content_div.get_text())
                if len(text) > 100:  # Only return substantial content
                    return text[:2000]  # Limit content length
        
        # Fallback: get all paragraph text
        paragraphs = soup.find_all('p')
        text_parts = []
        for p in paragraphs:
            text = self.clean_text(p.get_text())
            if len(text) > 20:  # Only include substantial paragraphs
                text_parts.append(text)
        
        combined_text = ' '.join(text_parts)
        return combined_text[:2000] if combined_text else ""
    
    def has_substantial_content(self, soup):
        """Check if the page has substantial content (not just navigation)"""
        if not soup:
            return False
        
        # Get all text content
        text = soup.get_text()
        clean = self.clean_text(text)
        
        # Consider substantial if more than 200 characters
        return len(clean) > 200
