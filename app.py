import os
import logging
from datetime import timedelta
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_compress import Compress

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Compression and caching
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = timedelta(days=30)
app.config["COMPRESS_ALGORITHM"] = "gzip"
app.config["COMPRESS_LEVEL"] = 6
app.config["COMPRESS_MIMETYPES"] = [
    "text/html",
    "text/css",
    "text/xml",
    "application/json",
    "application/javascript",
    "image/svg+xml",
]
Compress(app)

# Import routes after app creation to avoid circular imports
from routes import *
