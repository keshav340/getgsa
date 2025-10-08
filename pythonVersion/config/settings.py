"""
Application Configuration Module

This module loads and manages all configuration settings from environment variables.
Provides centralized configuration management for the entire application.
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """
    Application configuration class.
    All configuration values are loaded from environment variables with sensible defaults.
    """
    
    # Server Configuration
    PORT = int(os.getenv('PORT', 3000))
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database Configuration
    DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'data' / 'getgsa.db'))
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Ollama/AI Configuration
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2')
    OLLAMA_TIMEOUT = 60  # seconds
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', 0.8))
    
    # File Upload Configuration
    MAX_FILE_SIZE_MB = int(os.getenv('MAX_FILE_SIZE_MB', 10))
    MAX_CONTENT_LENGTH = MAX_FILE_SIZE_MB * 1024 * 1024  # Convert to bytes
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'pdf,docx,txt').split(','))
    UPLOAD_FOLDER = str(BASE_DIR / 'uploads')
    
    # Rate Limiting Configuration
    RATELIMIT_DEFAULT = f"{os.getenv('RATE_LIMIT_MAX_REQUESTS', 100)}/hour"
    RATELIMIT_STORAGE_URL = "memory://"
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGIN', '*')
    CORS_METHODS = ['GET', 'POST']
    CORS_ALLOW_HEADERS = ['Content-Type', 'Authorization']
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', str(BASE_DIR / 'logs' / 'combined.log'))
    ERROR_LOG_FILE = os.getenv('ERROR_LOG_FILE', str(BASE_DIR / 'logs' / 'error.log'))
    
    # Create necessary directories
    @staticmethod
    def init_directories():
        """Create necessary directories if they don't exist"""
        directories = [
            BASE_DIR / 'data',
            BASE_DIR / 'logs',
            BASE_DIR / 'uploads',
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# Initialize directories on import
Config.init_directories()
