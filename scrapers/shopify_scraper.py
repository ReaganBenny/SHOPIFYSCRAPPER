import logging
from .base_scraper import BaseScraper
from .product_scraper import ProductScraper
from .policy_scraper import PolicyScraper
from .contact_scraper import ContactScraper
from .social_scraper import SocialScraper

class ShopifyScraper(BaseScraper):
    """Main Shopify store scraper that coordinates all sub-scrapers"""
    
    def __init__(self):
        super().__init__()
        self.product_scraper = ProductScraper()
        self.policy_scraper = PolicyScraper()
        self.contact_scraper = ContactScraper()
        self.social_scraper = SocialScraper()
    
    def scrape_complete_store(self, store_url):
        """
        Scrape complete Shopify store and return comprehensive insights
        """
        try:
            # Get main page
            soup = self.get_page(store_url)
            if not soup:
                return None
            
            # Verify it's a Shopify store
            if not self.is_shopify_store(soup):
                logging.warning(f"URL {store_url} does not appear to be a Shopify store")
            
            # Initialize result structure
            result = {
                'store_info': {
                    'url': store_url,
                    'title': self.extract_store_title(soup),
                    'description': self.extract_store_description(soup),
                    'brand_context': self.extract_brand_context(soup, store_url)
                },
                'products': {
                    'hero_products': self.product_scraper.extract_hero_products(soup, store_url),
                    'all_products': self.product_scraper.extract_all_products(store_url)
                },
                'policies': {
                    'privacy_policy': self.policy_scraper.extract_privacy_policy(store_url),
                    'return_policy': self.policy_scraper.extract_return_policy(store_url),
                    'terms_of_service': self.policy_scraper.extract_terms_of_service(store_url)
                },
                'contact_info': self.contact_scraper.extract_contact_info(soup, store_url),
                'social_media': self.social_scraper.extract_social_handles(soup, store_url),
                'faqs': self.extract_faqs(store_url),
                'important_links': self.extract_important_links(soup, store_url)
            }
            
            return result
            
        except Exception as e:
            logging.error(f"Error scraping store {store_url}: {str(e)}")
            return None
    
    def extract_store_title(self, soup):
        """Extract store title from homepage"""
        title_tag = soup.find('title')
        if title_tag:
            return self.clean_text(title_tag.get_text())
        return ""
    
    def extract_store_description(self, soup):
        """Extract store description from meta tags"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return self.clean_text(meta_desc.get('content', ''))
        
        # Fallback to Open Graph description
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        if og_desc:
            return self.clean_text(og_desc.get('content', ''))
        
        return ""
    
    def extract_brand_context(self, soup, store_url):
        """Extract brand context/about information"""
        context = {
            'about_text': '',
            'mission_statement': '',
            'brand_story': ''
        }
        
        # Look for about page link
        about_links = soup.find_all('a', href=True)
        about_urls = []
        
        for link in about_links:
            href = link.get('href', '').lower()
            text = link.get_text().lower()
            if any(keyword in href or keyword in text for keyword in ['about', 'our-story', 'brand', 'mission']):
                about_url = self.get_absolute_url(store_url, link.get('href'))
                about_urls.append(about_url)
        
        # Scrape about pages
        for about_url in about_urls[:2]:  # Limit to first 2 about pages
            about_soup = self.get_page(about_url)
            if about_soup:
                # Extract main content
                content_selectors = [
                    'main', '.main-content', '#main', '.content',
                    '.page-content', '.rte', '.text-content'
                ]
                
                for selector in content_selectors:
                    content_div = about_soup.select_one(selector)
                    if content_div:
                        text = self.clean_text(content_div.get_text())
                        if len(text) > 100:  # Only use substantial content
                            context['about_text'] = text[:1000]  # Limit length
                            break
        
        return context
    
    def extract_faqs(self, store_url):
        """Extract FAQs from the store"""
        faqs = []
        
        # Look for FAQ page
        main_soup = self.get_page(store_url)
        if not main_soup:
            return faqs
        
        faq_links = main_soup.find_all('a', href=True)
        faq_urls = []
        
        for link in faq_links:
            href = link.get('href', '').lower()
            text = link.get_text().lower()
            if any(keyword in href or keyword in text for keyword in ['faq', 'help', 'support', 'questions']):
                faq_url = self.get_absolute_url(store_url, link.get('href'))
                faq_urls.append(faq_url)
        
        # Scrape FAQ pages
        for faq_url in faq_urls[:1]:  # Limit to first FAQ page
            faq_soup = self.get_page(faq_url)
            if faq_soup:
                # Look for common FAQ structures
                faq_items = []
                
                # Method 1: Details/summary structure
                details = faq_soup.find_all('details')
                for detail in details:
                    summary = detail.find('summary')
                    if summary:
                        question = self.clean_text(summary.get_text())
                        # Get content excluding the summary
                        answer_text = detail.get_text()
                        if summary.get_text() in answer_text:
                            answer_text = answer_text.replace(summary.get_text(), '', 1)
                        answer = self.clean_text(answer_text)
                        if question and answer:
                            faq_items.append({
                                'question': question,
                                'answer': answer[:500]  # Limit answer length
                            })
                
                # Method 2: H3/H4 followed by paragraphs
                if not faq_items:
                    headings = faq_soup.find_all(['h3', 'h4'])
                    for heading in headings:
                        question = self.clean_text(heading.get_text())
                        answer_parts = []
                        
                        # Get following siblings until next heading
                        current = heading.next_sibling
                        while current and current.name not in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                            if hasattr(current, 'get_text'):
                                text = self.clean_text(current.get_text())
                                if text:
                                    answer_parts.append(text)
                            current = current.next_sibling
                        
                        answer = ' '.join(answer_parts)
                        if question and answer and len(answer) > 20:
                            faq_items.append({
                                'question': question,
                                'answer': answer[:500]
                            })
                
                faqs.extend(faq_items[:10])  # Limit to 10 FAQs
        
        return faqs
    
    def extract_important_links(self, soup, store_url):
        """Extract important links like order tracking, contact us, blogs"""
        links = {
            'contact_us': '',
            'order_tracking': '',
            'blog': '',
            'shipping_info': '',
            'size_guide': ''
        }
        
        all_links = soup.find_all('a', href=True)
        
        for link in all_links:
            href = link.get('href', '').lower()
            text = link.get_text().lower()
            
            # Contact links
            if any(keyword in href or keyword in text for keyword in ['contact', 'reach-us', 'get-in-touch']):
                links['contact_us'] = self.get_absolute_url(store_url, link.get('href'))
            
            # Order tracking
            elif any(keyword in href or keyword in text for keyword in ['track', 'order-status', 'tracking']):
                links['order_tracking'] = self.get_absolute_url(store_url, link.get('href'))
            
            # Blog
            elif any(keyword in href or keyword in text for keyword in ['blog', 'news', 'articles']):
                links['blog'] = self.get_absolute_url(store_url, link.get('href'))
            
            # Shipping info
            elif any(keyword in href or keyword in text for keyword in ['shipping', 'delivery', 'fulfillment']):
                links['shipping_info'] = self.get_absolute_url(store_url, link.get('href'))
            
            # Size guide
            elif any(keyword in href or keyword in text for keyword in ['size-guide', 'sizing', 'fit-guide']):
                links['size_guide'] = self.get_absolute_url(store_url, link.get('href'))
        
        return {k: v for k, v in links.items() if v}  # Return only non-empty links
