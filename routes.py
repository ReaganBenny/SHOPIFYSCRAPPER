import logging
from flask import render_template, request, jsonify
from app import app
from scrapers.shopify_scraper import ShopifyScraper
from utils.validators import validate_shopify_url
from utils.rate_limiter import RateLimiter

# Initialize rate limiter and scraper
rate_limiter = RateLimiter()
scraper = ShopifyScraper()

@app.route('/')
def index():
    """Main page with web interface for testing the API"""
    return render_template('index.html')

@app.route('/api/scrape', methods=['POST'])
def scrape_shopify_store():
    """
    Main API endpoint for scraping Shopify stores
    Expects JSON payload with 'website_url' parameter
    """
    try:
        # Get data from request
        data = request.get_json()
        if not data or 'website_url' not in data:
            return jsonify({
                'error': 'Missing required parameter: website_url',
                'status': 'error'
            }), 400
        
        website_url = data['website_url'].strip()
        
        # Validate URL
        is_valid, error_message = validate_shopify_url(website_url)
        if not is_valid:
            return jsonify({
                'error': error_message,
                'status': 'error'
            }), 400
        
        # Check rate limiting
        if not rate_limiter.is_allowed(website_url):
            return jsonify({
                'error': 'Rate limit exceeded. Please try again later.',
                'status': 'error'
            }), 429
        
        # Perform scraping
        logging.info(f"Starting scrape for URL: {website_url}")
        result = scraper.scrape_complete_store(website_url)
        
        if result is None:
            return jsonify({
                'error': 'Website not found or not accessible',
                'status': 'error'
            }), 401
        
        logging.info(f"Scraping completed successfully for: {website_url}")
        return jsonify({
            'data': result,
            'status': 'success',
            'website_url': website_url
        }), 200
        
    except Exception as e:
        logging.error(f"Internal server error during scraping: {str(e)}")
        return jsonify({
            'error': 'Internal server error occurred during scraping',
            'status': 'error'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Shopify Store Scraper API'
    }), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'status': 'error'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal server error',
        'status': 'error'
    }), 500
