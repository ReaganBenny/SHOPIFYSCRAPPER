// Shopify Store Scraper Frontend Application

class ShopifyScraper {
    constructor() {
        this.form = document.getElementById('scrapeForm');
        this.urlInput = document.getElementById('websiteUrl');
        this.scrapeBtn = document.getElementById('scrapeBtn');
        this.loadingState = document.getElementById('loadingState');
        this.errorState = document.getElementById('errorState');
        this.errorMessage = document.getElementById('errorMessage');
        this.resultsSection = document.getElementById('resultsSection');
        this.downloadBtn = document.getElementById('downloadBtn');
        
        this.currentData = null;
        
        this.init();
    }
    
    init() {
        this.form.addEventListener('submit', this.handleSubmit.bind(this));
        this.downloadBtn.addEventListener('click', this.downloadResults.bind(this));
        
        // Add example URLs for testing
        this.addExampleUrls();
    }
    
    addExampleUrls() {
        const examples = [
            'allbirds.com',
            'gymeight.com',
            'tentree.com'
        ];
        
        const datalist = document.createElement('datalist');
        datalist.id = 'urlExamples';
        
        examples.forEach(url => {
            const option = document.createElement('option');
            option.value = `https://${url}`;
            datalist.appendChild(option);
        });
        
        this.urlInput.setAttribute('list', 'urlExamples');
        document.body.appendChild(datalist);
    }
    
    async handleSubmit(e) {
        e.preventDefault();
        
        const url = this.urlInput.value.trim();
        if (!url) return;
        
        this.showLoading();
        this.hideError();
        this.hideResults();
        
        try {
            const response = await fetch('/api/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ website_url: url })
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Request failed');
            }
            
            this.currentData = data;
            this.displayResults(data);
            
        } catch (error) {
            this.showError(error.message);
        } finally {
            this.hideLoading();
        }
    }
    
    showLoading() {
        this.scrapeBtn.disabled = true;
        this.scrapeBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Scraping...';
        this.loadingState.style.display = 'block';
    }
    
    hideLoading() {
        this.scrapeBtn.disabled = false;
        this.scrapeBtn.innerHTML = '<i class="fas fa-play me-2"></i>Start Scraping';
        this.loadingState.style.display = 'none';
    }
    
    showError(message) {
        this.errorMessage.textContent = message;
        this.errorState.style.display = 'block';
    }
    
    hideError() {
        this.errorState.style.display = 'none';
    }
    
    hideResults() {
        this.resultsSection.style.display = 'none';
    }
    
    displayResults(data) {
        this.displayStoreInfo(data.data.store_info);
        this.displayProducts(data.data.products);
        this.displayContactInfo(data.data.contact_info);
        this.displaySocialMedia(data.data.social_media);
        this.displayRawJSON(data);
        
        this.resultsSection.style.display = 'block';
        this.resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    displayStoreInfo(storeInfo) {
        const container = document.getElementById('storeInfo');
        
        container.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <h5 class="text-light">Store Title</h5>
                    <p class="text-muted">${storeInfo.title || 'Not found'}</p>
                    
                    <h5 class="text-light">URL</h5>
                    <p class="text-muted">
                        <a href="${storeInfo.url}" target="_blank" class="text-primary">
                            ${storeInfo.url}
                        </a>
                    </p>
                </div>
                <div class="col-md-6">
                    <h5 class="text-light">Description</h5>
                    <p class="text-muted">${storeInfo.description || 'Not found'}</p>
                    
                    <h5 class="text-light">Brand Context</h5>
                    <p class="text-muted">${storeInfo.brand_context?.about_text?.substring(0, 200) || 'Not found'}${storeInfo.brand_context?.about_text?.length > 200 ? '...' : ''}</p>
                </div>
            </div>
        `;
    }
    
    displayProducts(products) {
        const container = document.getElementById('productsInfo');
        
        let html = '<div class="row">';
        
        // Hero Products
        html += '<div class="col-md-6"><h5 class="text-secondary">Hero Products</h5>';
        if (products.hero_products && products.hero_products.length > 0) {
            products.hero_products.forEach(product => {
                html += this.createProductCard(product);
            });
        } else {
            html += '<p class="text-muted">No hero products found</p>';
        }
        html += '</div>';
        
        // All Products (show first 6)
        html += '<div class="col-md-6"><h5 class="text-secondary">All Products (Sample)</h5>';
        if (products.all_products && products.all_products.length > 0) {
            const sampleProducts = products.all_products.slice(0, 6);
            sampleProducts.forEach(product => {
                html += this.createProductCard(product);
            });
            if (products.all_products.length > 6) {
                html += `<p class="text-muted"><small>... and ${products.all_products.length - 6} more products</small></p>`;
            }
        } else {
            html += '<p class="text-muted">No products found</p>';
        }
        html += '</div>';
        
        html += '</div>';
        container.innerHTML = html;
    }
    
    createProductCard(product) {
        return `
            <div class="product-card">
                <div class="d-flex align-items-center">
                    ${product.image_url ? `<img src="${product.image_url}" class="product-image me-3" alt="${product.name}" loading="lazy" decoding="async" referrerpolicy="no-referrer">` : '<div class="bg-secondary rounded me-3" style="width: 80px; height: 80px; display: flex; align-items: center; justify-content: center;"><i class="fas fa-image text-muted"></i></div>'}
                    <div class="flex-grow-1">
                        <h6 class="mb-1">${product.name}</h6>
                        <p class="text-success mb-1">${product.price}</p>
                        ${product.product_url ? `<a href="${product.product_url}" target="_blank" class="btn btn-sm btn-outline-primary">View Product</a>` : ''}
                    </div>
                </div>
            </div>
        `;
    }
    
    displayContactInfo(contactInfo) {
        const container = document.getElementById('contactInfo');
        
        let html = '<div class="row">';
        
        // Emails
        html += '<div class="col-md-6">';
        html += '<h5 class="text-secondary">Email Addresses</h5>';
        if (contactInfo.emails && contactInfo.emails.length > 0) {
            contactInfo.emails.forEach(email => {
                html += `
                    <div class="contact-item">
                        <i class="fas fa-envelope"></i>
                        <a href="mailto:${email}" class="text-decoration-none">${email}</a>
                    </div>
                `;
            });
        } else {
            html += '<p class="text-muted">No email addresses found</p>';
        }
        
        // Phone Numbers
        html += '<h5 class="text-secondary mt-3">Phone Numbers</h5>';
        if (contactInfo.phone_numbers && contactInfo.phone_numbers.length > 0) {
            contactInfo.phone_numbers.forEach(phone => {
                html += `
                    <div class="contact-item">
                        <i class="fas fa-phone"></i>
                        <a href="tel:${phone}" class="text-decoration-none">${phone}</a>
                    </div>
                `;
            });
        } else {
            html += '<p class="text-muted">No phone numbers found</p>';
        }
        html += '</div>';
        
        // Addresses and other info
        html += '<div class="col-md-6">';
        html += '<h5 class="text-secondary">Addresses</h5>';
        if (contactInfo.addresses && contactInfo.addresses.length > 0) {
            contactInfo.addresses.forEach(address => {
                html += `
                    <div class="contact-item">
                        <i class="fas fa-map-marker-alt"></i>
                        <span>${address}</span>
                    </div>
                `;
            });
        } else {
            html += '<p class="text-muted">No addresses found</p>';
        }
        
        // Additional contact features
        html += '<h5 class="text-secondary mt-3">Contact Features</h5>';
        if (contactInfo.contact_form_url) {
            html += `
                <div class="contact-item">
                    <i class="fas fa-form"></i>
                    <a href="${contactInfo.contact_form_url}" target="_blank" class="text-decoration-none">Contact Form</a>
                </div>
            `;
        }
        if (contactInfo.live_chat) {
            html += `
                <div class="contact-item">
                    <i class="fas fa-comments"></i>
                    <span>Live Chat Available</span>
                </div>
            `;
        }
        if (!contactInfo.contact_form_url && !contactInfo.live_chat) {
            html += '<p class="text-muted">No additional contact features found</p>';
        }
        
        html += '</div></div>';
        container.innerHTML = html;
    }
    
    displaySocialMedia(socialMedia) {
        const container = document.getElementById('socialInfo');
        
        if (Object.keys(socialMedia).length === 0) {
            container.innerHTML = '<p class="text-muted">No social media handles found</p>';
            return;
        }
        
        let html = '<div class="d-flex flex-wrap">';
        
        const socialIcons = {
            instagram: 'fab fa-instagram',
            facebook: 'fab fa-facebook',
            tiktok: 'fab fa-tiktok',
            twitter: 'fab fa-twitter',
            youtube: 'fab fa-youtube',
            pinterest: 'fab fa-pinterest',
            linkedin: 'fab fa-linkedin',
            snapchat: 'fab fa-snapchat'
        };
        
        Object.entries(socialMedia).forEach(([platform, handle]) => {
            const icon = socialIcons[platform] || 'fas fa-link';
            html += `
                <a href="${this.getSocialUrl(platform, handle)}" target="_blank" class="social-link">
                    <i class="${icon} me-2"></i>
                    ${handle}
                </a>
            `;
        });
        
        html += '</div>';
        container.innerHTML = html;
    }
    
    getSocialUrl(platform, handle) {
        const cleanHandle = handle.replace('@', '');
        
        const baseUrls = {
            instagram: 'https://instagram.com/',
            facebook: 'https://facebook.com/',
            tiktok: 'https://tiktok.com/@',
            twitter: 'https://twitter.com/',
            youtube: handle, // Usually full URL
            pinterest: 'https://pinterest.com/',
            linkedin: handle, // Usually full URL
            snapchat: 'https://snapchat.com/add/'
        };
        
        const baseUrl = baseUrls[platform];
        if (!baseUrl) return '#';
        
        if (platform === 'youtube' || platform === 'linkedin') {
            return handle.startsWith('http') ? handle : `https://${handle}`;
        }
        
        return baseUrl + cleanHandle;
    }
    
    displayRawJSON(data) {
        const container = document.getElementById('rawJson');
        container.textContent = JSON.stringify(data, null, 2);
    }
    
    downloadResults() {
        if (!this.currentData) return;
        
        const dataStr = JSON.stringify(this.currentData, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        
        const link = document.createElement('a');
        link.href = URL.createObjectURL(dataBlob);
        
        const url = new URL(this.currentData.website_url);
        const domain = url.hostname.replace('www.', '');
        link.download = `shopify-scrape-${domain}-${new Date().toISOString().split('T')[0]}.json`;
        
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ShopifyScraper();
});

// Add some utility functions for better UX
document.addEventListener('DOMContentLoaded', () => {
    // Add tooltips to buttons
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});
