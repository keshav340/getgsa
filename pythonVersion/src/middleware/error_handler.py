"""
Error Handler Middleware

Provides centralized error handling for the Flask application.
Catches and formats all exceptions with appropriate HTTP status codes.
"""

from flask import jsonify
from werkzeug.exceptions import HTTPException
from src.utils.logger import logger


class AppError(Exception):
    """
    Custom application error with HTTP status code.
    
    Attributes:
        status_code: HTTP status code
        message: Error message
        payload: Additional error data
    """
    
    def __init__(self, status_code: int, message: str, payload: dict = None):
        """
        Initialize AppError.
        
        Args:
            status_code: HTTP status code (400, 404, 500, etc.)
            message: Human-readable error message
            payload: Optional additional error data
        """
        super().__init__()
        self.status_code = status_code
        self.message = message
        self.payload = payload or {}
    
    def to_dict(self) -> dict:
        """
        Convert error to dictionary for JSON response.
        
        Returns:
            Dictionary containing error details
        """
        error_dict = dict(self.payload)
        error_dict['status'] = 'error'
        error_dict['message'] = self.message
        error_dict['code'] = self.status_code
        return error_dict


def register_error_handlers(app):
    """
    Register error handlers with Flask app.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        """Handle custom AppError exceptions"""
        logger.error(f"AppError: {error.message}", extra={'status_code': error.status_code})
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        """Handle Werkzeug HTTP exceptions"""
        logger.error(f"HTTPException: {error.description}", extra={'status_code': error.code})
        response = jsonify({
            'status': 'error',
            'message': error.description,
            'code': error.code
        })
        response.status_code = error.code
        return response
    
    @app.errorhandler(Exception)
    def handle_generic_exception(error: Exception):
        """Handle all uncaught exceptions"""
        logger.exception(f"Unhandled exception: {str(error)}")
        response = jsonify({
            'status': 'error',
            'message': 'An internal server error occurred',
            'code': 500
        })
        response.status_code = 500
        return response
    
    @app.errorhandler(413)
    def handle_file_too_large(error):
        """Handle file size exceeded errors"""
        logger.warning("File upload exceeds maximum size")
        response = jsonify({
            'status': 'error',
            'message': f'File size exceeds maximum allowed size',
            'code': 413
        })
        response.status_code = 413
        return response
