import re
import logging
from .base_scraper import BaseScraper

class ContactScraper(BaseScraper):
    """Scraper for extracting contact information from Shopify stores"""
    
    def extract_contact_info(self, soup, store_url):
        """Extract comprehensive contact information"""
        contact_info = {
            'emails': [],
            'phone_numbers': [],
            'addresses': [],
            'contact_form_url': '',
            'live_chat': False
        }
        
        try:
            # Extract from main page first
            self.extract_contact_from_soup(soup, contact_info)
            
            # Look for dedicated contact page
            contact_page_url = self.find_contact_page(soup, store_url)
            if contact_page_url:
                contact_soup = self.get_page(contact_page_url)
                if contact_soup:
                    self.extract_contact_from_soup(contact_soup, contact_info)
                    contact_info['contact_form_url'] = contact_page_url
            
            # Check footer for additional contact info
            footer = soup.find('footer')
            if footer:
                self.extract_contact_from_soup(footer, contact_info)
            
            # Remove duplicates
            contact_info['emails'] = list(set(contact_info['emails']))
            contact_info['phone_numbers'] = list(set(contact_info['phone_numbers']))
            contact_info['addresses'] = list(set(contact_info['addresses']))
            
        except Exception as e:
            logging.error(f"Error extracting contact info: {str(e)}")
        
        return contact_info
    
    def extract_contact_from_soup(self, soup, contact_info):
        """Extract contact information from a BeautifulSoup object"""
        if not soup:
            return
        
        page_text = soup.get_text()
        
        # Extract email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, page_text)
        
        # Filter out common non-contact emails
        filtered_emails = []
        exclude_patterns = ['noreply', 'no-reply', 'donotreply', 'example.com', 'test.com']
        
        for email in emails:
            if not any(pattern in email.lower() for pattern in exclude_patterns):
                filtered_emails.append(email)
        
        contact_info['emails'].extend(filtered_emails)
        
        # Extract phone numbers (various formats)
        phone_patterns = [
            r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # US format
            r'\+?([0-9]{1,3})[-.\s]?([0-9]{3,4})[-.\s]?([0-9]{3,4})[-.\s]?([0-9]{3,4})',  # International
            r'\(([0-9]{3})\)[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'  # (xxx) xxx-xxxx
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, page_text)
            for match in matches:
                if isinstance(match, tuple):
                    phone = ''.join(match)
                else:
                    phone = match
                
                # Basic validation - phone numbers should be at least 10 digits
                digits_only = re.sub(r'\D', '', phone)
                if len(digits_only) >= 10:
                    contact_info['phone_numbers'].append(phone)
        
        # Extract addresses (basic pattern matching)
        # Look for text that contains address-like patterns
        address_indicators = ['address', 'location', 'street', 'avenue', 'road', 'blvd', 'suite']
        address_pattern = r'([0-9]+\s+[A-Za-z\s,]+(?:street|st|avenue|ave|road|rd|blvd|boulevard|suite|ste)[A-Za-z\s,0-9]*)'
        
        text_content = soup.get_text()
        for line in text_content.split('\n'):
            line = line.strip()
            if any(indicator in line.lower() for indicator in address_indicators):
                # Look for address-like patterns in this line and surrounding lines
                if len(line) > 20 and len(line) < 200:  # Reasonable address length
                    contact_info['addresses'].append(self.clean_text(line))
        
        # Check for live chat indicators
        chat_indicators = ['live chat', 'chat with us', 'intercom', 'zendesk', 'tawk.to']
        scripts = soup.find_all('script')
        
        for script in scripts:
            script_content = script.get_text().lower()
            script_src = script.get('src', '').lower()
            
            if any(indicator in script_content or indicator in script_src for indicator in chat_indicators):
                contact_info['live_chat'] = True
                break
    
    def find_contact_page(self, soup, store_url):
        """Find the URL of the contact page"""
        contact_keywords = ['contact', 'contact-us', 'reach-us', 'get-in-touch', 'support']
        
        all_links = soup.find_all('a', href=True)
        
        for link in all_links:
            href = link.get('href', '').lower()
            text = link.get_text().lower()
            
            for keyword in contact_keywords:
                if keyword in href or keyword in text:
                    return self.get_absolute_url(store_url, link.get('href'))
        
        # Try common contact page URLs
        common_contact_paths = [
            '/pages/contact', '/contact', '/contact-us',
            '/pages/contact-us', '/support', '/help'
        ]
        
        for path in common_contact_paths:
            test_url = f"{store_url.rstrip('/')}{path}"
            test_soup = self.get_page(test_url)
            if test_soup and self.has_contact_content(test_soup):
                return test_url
        
        return None
    
    def has_contact_content(self, soup):
        """Check if page contains contact-related content"""
        if not soup:
            return False
        
        text = soup.get_text().lower()
        contact_indicators = ['contact', 'email', 'phone', 'address', 'get in touch', 'reach us']
        
        return any(indicator in text for indicator in contact_indicators)
