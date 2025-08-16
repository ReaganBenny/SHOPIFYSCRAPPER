# Shopify Store Scraper API

## Overview

This is a Python Flask-based web scraping application designed to extract comprehensive brand insights from Shopify stores. The application provides both a web interface and REST API endpoint to analyze Shopify stores and extract detailed information including products, policies, contact information, and social media handles. The system is built with a modular architecture using specialized scrapers for different types of data extraction.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework
- **Flask**: Lightweight WSGI web application framework chosen for its simplicity and flexibility
- **ProxyFix**: Middleware for handling proxy headers in deployment environments
- **Session Management**: Built-in Flask sessions with configurable secret key for security

### Scraping Architecture
- **Modular Scraper Design**: Base scraper class with specialized implementations for different data types
- **Rate Limiting**: Built-in rate limiter to prevent overwhelming target websites (5 requests per 60-second window)
- **Respectful Scraping**: Implements delays between requests and proper User-Agent headers
- **BeautifulSoup**: HTML parsing library for extracting structured data from web pages

### Scraper Components
1. **ShopifyScraper**: Main coordinator that orchestrates all sub-scrapers
2. **ProductScraper**: Extracts product information including hero products and full product catalogs
3. **PolicyScraper**: Retrieves privacy policies, return policies, and terms of service
4. **ContactScraper**: Extracts contact information including emails, phone numbers, and addresses
5. **SocialScraper**: Identifies social media handles and profile links

### Data Validation
- **URL Validation**: Comprehensive validation for Shopify store URLs with proper error handling
- **Domain Verification**: Checks for valid domain structure and format
- **Input Sanitization**: Proper cleaning and validation of all user inputs

### Frontend Architecture
- **Bootstrap 5**: Modern responsive UI framework with dark theme support
- **Progressive Enhancement**: JavaScript-powered interface that degrades gracefully
- **Real-time Feedback**: Loading states, progress indicators, and error handling
- **Download Functionality**: Export scraped data in JSON format

### Error Handling & Logging
- **Comprehensive Logging**: Debug-level logging throughout the application
- **Graceful Degradation**: Robust error handling that continues scraping even when individual components fail
- **User-Friendly Errors**: Clear error messages for API consumers and web interface users

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web application framework and routing
- **Werkzeug**: WSGI utilities and middleware support

### Web Scraping Dependencies
- **requests**: HTTP library for making web requests with session management
- **BeautifulSoup4**: HTML/XML parsing library for data extraction
- **urllib**: URL parsing and manipulation utilities

### Frontend Dependencies
- **Bootstrap 5 CDN**: CSS framework for responsive design
- **Font Awesome**: Icon library for enhanced UI elements
- **Custom CSS/JS**: Application-specific styling and functionality

### Development Dependencies
- **Python 3.x**: Runtime environment with standard library modules
- **logging**: Built-in Python logging system for debugging and monitoring

### Optional Database Integration
- The application is designed to support MySQL database integration as specified in project requirements, though current implementation uses in-memory data processing
- Database schema can be added for persistent storage of scraping results and user sessions