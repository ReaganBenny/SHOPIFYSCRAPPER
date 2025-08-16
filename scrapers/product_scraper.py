import logging
import json
from .base_scraper import BaseScraper

class ProductScraper(BaseScraper):
    """Scraper for extracting product information from Shopify stores"""
    
    def extract_hero_products(self, soup, store_url):
        """Extract featured/hero products from the homepage"""
        products = []
        
        # Look for product cards on homepage
        product_selectors = [
            '.product-card', '.product-item', '.featured-product',
            '.product', '[data-product-id]', '.grid-product__content'
        ]
        
        for selector in product_selectors:
            product_elements = soup.select(selector)
            for element in product_elements[:6]:  # Limit to 6 hero products
                product = self.extract_product_from_element(element, store_url)
                if product and product not in products:
                    products.append(product)
        
        return products[:6]  # Ensure we don't exceed 6 products
    
    def extract_all_products(self, store_url):
        """Extract all products from the store using collections and product pages"""
        all_products = []
        
        try:
            # Try to access /collections/all or /products.json
            collections_url = f"{store_url.rstrip('/')}/collections/all"
            soup = self.get_page(collections_url)
            
            if soup:
                product_elements = soup.select('.product-card, .product-item, .grid-product__content, .product')
                
                for element in product_elements:
                    product = self.extract_product_from_element(element, store_url)
                    if product and product not in all_products:
                        all_products.append(product)
            
            # Try to get products via JSON API if available
            if len(all_products) < 10:  # If we didn't get many products, try JSON API
                try:
                    products_json_url = f"{store_url.rstrip('/')}/products.json"
                    json_soup = self.get_page(products_json_url)
                    if json_soup and json_soup.get_text():
                        # The page might return JSON as text
                        json_text = json_soup.get_text()
                        if json_text.strip().startswith('{'):
                            products_data = json.loads(json_text)
                            if 'products' in products_data:
                                for product_data in products_data['products'][:20]:  # Limit to 20
                                    product = self.format_product_from_json(product_data, store_url)
                                    if product and product not in all_products:
                                        all_products.append(product)
                except:
                    pass  # JSON API might not be available
            
        except Exception as e:
            logging.error(f"Error extracting all products: {str(e)}")
        
        return all_products[:50]  # Limit to 50 products total
    
    def extract_product_from_element(self, element, store_url):
        """Extract product information from a product element"""
        try:
            product = {
                'name': '',
                'price': '',
                'image_url': '',
                'product_url': '',
                'description': ''
            }
            
            # Extract name
            name_selectors = [
                '.product-title', '.product-name', 'h3', 'h2',
                '.grid-product__title', '.product-card__title'
            ]
            
            for selector in name_selectors:
                name_elem = element.select_one(selector)
                if name_elem:
                    product['name'] = self.clean_text(name_elem.get_text())
                    break
            
            # Extract price
            price_selectors = [
                '.price', '.product-price', '.money', '.grid-product__price',
                '[data-price]', '.price-item'
            ]
            
            for selector in price_selectors:
                price_elem = element.select_one(selector)
                if price_elem:
                    product['price'] = self.clean_text(price_elem.get_text())
                    break
            
            # Extract image
            img_elem = element.select_one('img')
            if img_elem:
                img_src = img_elem.get('src') or img_elem.get('data-src')
                if img_src:
                    product['image_url'] = self.get_absolute_url(store_url, img_src)
            
            # Extract product URL
            link_elem = element.select_one('a')
            if link_elem:
                href = link_elem.get('href')
                if href:
                    product['product_url'] = self.get_absolute_url(store_url, href)
            
            # Only return product if we have at least name and price
            if product['name'] and product['price']:
                return product
            
        except Exception as e:
            logging.error(f"Error extracting product from element: {str(e)}")
        
        return None
    
    def format_product_from_json(self, product_data, store_url):
        """Format product data from JSON API response"""
        try:
            product = {
                'name': product_data.get('title', ''),
                'price': '',
                'image_url': '',
                'product_url': f"{store_url.rstrip('/')}/products/{product_data.get('handle', '')}",
                'description': self.clean_text(product_data.get('body_html', ''))[:200]
            }
            
            # Extract price from variants
            variants = product_data.get('variants', [])
            if variants:
                price = variants[0].get('price', '')
                if price:
                    product['price'] = f"${price}"
            
            # Extract image
            images = product_data.get('images', [])
            if images:
                product['image_url'] = images[0].get('src', '')
            
            return product if product['name'] else None
            
        except Exception as e:
            logging.error(f"Error formatting product from JSON: {str(e)}")
            return None
