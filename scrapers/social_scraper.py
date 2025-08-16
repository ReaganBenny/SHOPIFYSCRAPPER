import re
import logging
from .base_scraper import BaseScraper

class SocialScraper(BaseScraper):
    """Scraper for extracting social media handles and links"""
    
    def extract_social_handles(self, soup, store_url):
        """Extract social media handles and profiles"""
        social_media = {
            'instagram': '',
            'facebook': '',
            'tiktok': '',
            'twitter': '',
            'youtube': '',
            'pinterest': '',
            'linkedin': '',
            'snapchat': ''
        }
        
        try:
            # Extract from main page
            self.extract_social_from_soup(soup, social_media)
            
            # Check footer specifically
            footer = soup.find('footer')
            if footer:
                self.extract_social_from_soup(footer, social_media)
            
            # Look for social media sections
            social_sections = soup.find_all(['div', 'section'], class_=re.compile(r'social|follow'))
            for section in social_sections:
                self.extract_social_from_soup(section, social_media)
            
        except Exception as e:
            logging.error(f"Error extracting social media handles: {str(e)}")
        
        return {k: v for k, v in social_media.items() if v}  # Return only non-empty values
    
    def extract_social_from_soup(self, soup, social_media):
        """Extract social media links from a BeautifulSoup object"""
        if not soup:
            return
        
        # Find all links
        all_links = soup.find_all('a', href=True)
        
        for link in all_links:
            href = link.get('href', '').lower()
            
            # Instagram
            if 'instagram.com' in href and not social_media['instagram']:
                handle = self.extract_handle_from_url(href, 'instagram.com')
                if handle:
                    social_media['instagram'] = f"@{handle}" if not handle.startswith('@') else handle
            
            # Facebook
            elif 'facebook.com' in href and not social_media['facebook']:
                handle = self.extract_handle_from_url(href, 'facebook.com')
                if handle:
                    social_media['facebook'] = handle
            
            # TikTok
            elif 'tiktok.com' in href and not social_media['tiktok']:
                handle = self.extract_handle_from_url(href, 'tiktok.com')
                if handle:
                    social_media['tiktok'] = f"@{handle}" if not handle.startswith('@') else handle
            
            # Twitter/X
            elif ('twitter.com' in href or 'x.com' in href) and not social_media['twitter']:
                domain = 'twitter.com' if 'twitter.com' in href else 'x.com'
                handle = self.extract_handle_from_url(href, domain)
                if handle:
                    social_media['twitter'] = f"@{handle}" if not handle.startswith('@') else handle
            
            # YouTube
            elif 'youtube.com' in href and not social_media['youtube']:
                if '/channel/' in href or '/c/' in href or '/user/' in href or '/@' in href:
                    social_media['youtube'] = href
            
            # Pinterest
            elif 'pinterest.com' in href and not social_media['pinterest']:
                handle = self.extract_handle_from_url(href, 'pinterest.com')
                if handle:
                    social_media['pinterest'] = handle
            
            # LinkedIn
            elif 'linkedin.com' in href and not social_media['linkedin']:
                if '/company/' in href or '/in/' in href:
                    social_media['linkedin'] = href
            
            # Snapchat
            elif 'snapchat.com' in href and not social_media['snapchat']:
                handle = self.extract_handle_from_url(href, 'snapchat.com')
                if handle:
                    social_media['snapchat'] = handle
        
        # Also check for social media handles in text content (backup method)
        text_content = soup.get_text()
        self.extract_handles_from_text(text_content, social_media)
    
    def extract_handle_from_url(self, url, domain):
        """Extract username/handle from social media URL"""
        try:
            # Remove protocol and domain
            path = url.split(domain)[-1]
            
            # Remove query parameters and fragments
            path = path.split('?')[0].split('#')[0]
            
            # Split by / and get the first non-empty part
            parts = [part for part in path.split('/') if part and part != '']
            
            if parts:
                handle = parts[0]
                
                # Filter out common non-handle parts
                exclude_parts = ['pages', 'profile', 'user', 'channel', 'c', 'home', 'about']
                if handle.lower() not in exclude_parts and len(handle) > 0:
                    return handle
            
        except Exception as e:
            logging.error(f"Error extracting handle from URL {url}: {str(e)}")
        
        return None
    
    def extract_handles_from_text(self, text, social_media):
        """Extract social media handles from text content (backup method)"""
        try:
            # Instagram handles in text
            if not social_media['instagram']:
                ig_pattern = r'@([a-zA-Z0-9._]{1,30})'
                ig_matches = re.findall(ig_pattern, text)
                for match in ig_matches:
                    if len(match) > 2:  # Reasonable handle length
                        social_media['instagram'] = f"@{match}"
                        break
            
            # TikTok handles in text
            if not social_media['tiktok']:
                tiktok_pattern = r'@([a-zA-Z0-9._]{1,24})'
                tiktok_context = text.lower()
                if 'tiktok' in tiktok_context:
                    tiktok_matches = re.findall(tiktok_pattern, text)
                    for match in tiktok_matches:
                        if len(match) > 2:
                            social_media['tiktok'] = f"@{match}"
                            break
        
        except Exception as e:
            logging.error(f"Error extracting handles from text: {str(e)}")
