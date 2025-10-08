"""
Main Flask Application

Entry point for the GetGSA Python application.
Configures Flask app, registers routes, initializes database and vector store.
"""

import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman

from config.settings import Config
from src.utils.logger import logger
from src.middleware.error_handler import register_error_handlers
from src.db import init_database
from src.services import init_vector_store
from src.routes import ingest_bp, analyze_bp, health_bp


def create_app():
    """
    Application factory pattern for creating Flask app.
    
    Returns:
        Configured Flask application instance
    """
    # Create Flask app
    app = Flask(__name__, 
                static_folder='../public',
                static_url_path='')
    
    # Load configuration
    app.config.from_object(Config)
    
    # Setup CORS (Cross-Origin Resource Sharing)
    CORS(app, 
         origins=Config.CORS_ORIGINS,
         methods=Config.CORS_METHODS,
         allow_headers=Config.CORS_ALLOW_HEADERS)
    
    # Setup security headers with Talisman
    # In development, we're more permissive with CSP for ease of use
    csp = {
        'default-src': ["'self'"],
        'style-src': ["'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net"],
        'script-src': ["'self'", "'unsafe-inline'"],
        'img-src': ["'self'", "data:", "https:"],
    }
    
    if Config.FLASK_ENV == 'development':
        # Disable HTTPS enforcement in development
        Talisman(app, 
                force_https=False,
                content_security_policy=csp)
    else:
        Talisman(app,
                content_security_policy=csp)
    
    # Setup rate limiting
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=[Config.RATELIMIT_DEFAULT],
        storage_uri=Config.RATELIMIT_STORAGE_URL
    )
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register API blueprints
    app.register_blueprint(ingest_bp, url_prefix='/api/ingest')
    app.register_blueprint(analyze_bp, url_prefix='/api/analyze')
    app.register_blueprint(health_bp, url_prefix='/api/healthz')
    
    # Serve static files (frontend)
    @app.route('/')
    def index():
        """Serve the main frontend page"""
        return send_from_directory(app.static_folder, 'index.html')
    
    @app.route('/<path:path>')
    def serve_static(path):
        """Serve static files or fallback to index.html for SPA routing"""
        file_path = os.path.join(app.static_folder, path)
        if os.path.exists(file_path):
            return send_from_directory(app.static_folder, path)
        else:
            # Fallback to index.html for client-side routing
            return send_from_directory(app.static_folder, 'index.html')
    
    return app


def initialize_services():
    """
    Initialize database and vector store.
    
    Called once at application startup.
    """
    try:
        # Initialize database
        logger.info("Initializing database...")
        init_database()
        logger.info("Database initialized successfully")
        
        # Initialize vector store with GSA rules
        logger.info("Initializing vector store...")
        init_vector_store()
        logger.info("Vector store initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        raise


# Create application instance
app = create_app()


if __name__ == '__main__':
    """
    Run the application in development mode.
    
    For production, use a WSGI server like Gunicorn:
        gunicorn -w 4 -b 0.0.0.0:3000 app:app
    """
    try:
        # Initialize services before starting server
        initialize_services()
        
        # Start Flask development server
        logger.info(f"Starting GetGSA server on port {Config.PORT}")
        logger.info(f"Environment: {Config.FLASK_ENV}")
        logger.info(f"Access the application at http://localhost:{Config.PORT}")
        
        app.run(
            host='0.0.0.0',
            port=Config.PORT,
            debug=Config.DEBUG
        )
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        raise
