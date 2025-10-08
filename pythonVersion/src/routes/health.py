"""
Health Check Route

Provides system health monitoring endpoint.
Main endpoint: GET /api/healthz
"""

import requests
from flask import Blueprint, jsonify
from config.settings import Config
from src.db import get_db_session
from src.services import get_vector_store
from src.utils.logger import logger

# Create Blueprint for health routes
health_bp = Blueprint('health', __name__)


@health_bp.route('', methods=['GET'])
def health_check():
    """
    Check system health status.
    
    Verifies:
    - Database connectivity
    - AI service (Ollama) availability
    - Vector store initialization
    
    Returns:
        JSON response with health status of all components
    """
    health_status = {
        'status': 'healthy',
        'timestamp': '',
        'services': {
            'database': {'status': 'unknown', 'message': ''},
            'ai_service': {'status': 'unknown', 'message': ''},
            'vector_store': {'status': 'unknown', 'message': ''}
        }
    }
    
    overall_healthy = True
    
    # Check database connectivity
    try:
        from sqlalchemy import text
        session = get_db_session()
        # Try a simple query
        session.execute(text('SELECT 1'))
        session.close()
        
        health_status['services']['database'] = {
            'status': 'healthy',
            'message': 'Database connection successful'
        }
        logger.debug("Database health check: OK")
        
    except Exception as e:
        health_status['services']['database'] = {
            'status': 'unhealthy',
            'message': f'Database connection failed: {str(e)}'
        }
        overall_healthy = False
        logger.error(f"Database health check failed: {str(e)}")
    
    # Check AI service (Ollama) availability
    try:
        response = requests.get(
            f"{Config.OLLAMA_BASE_URL}/api/tags",
            timeout=5
        )
        response.raise_for_status()
        
        # Check if our model is available
        data = response.json()
        models = data.get('models', [])
        model_names = [model.get('name', '') for model in models]
        
        if Config.OLLAMA_MODEL in model_names or any(Config.OLLAMA_MODEL in name for name in model_names):
            health_status['services']['ai_service'] = {
                'status': 'healthy',
                'message': f'Ollama service running with model {Config.OLLAMA_MODEL}'
            }
            logger.debug("AI service health check: OK")
        else:
            health_status['services']['ai_service'] = {
                'status': 'degraded',
                'message': f'Ollama running but model {Config.OLLAMA_MODEL} not found'
            }
            overall_healthy = False
            logger.warning(f"AI service health check: Model {Config.OLLAMA_MODEL} not found")
        
    except requests.exceptions.ConnectionError:
        health_status['services']['ai_service'] = {
            'status': 'unhealthy',
            'message': 'Cannot connect to Ollama service. Is it running?'
        }
        overall_healthy = False
        logger.error("AI service health check failed: Connection refused")
        
    except Exception as e:
        health_status['services']['ai_service'] = {
            'status': 'unhealthy',
            'message': f'AI service check failed: {str(e)}'
        }
        overall_healthy = False
        logger.error(f"AI service health check failed: {str(e)}")
    
    # Check vector store
    try:
        vector_store = get_vector_store()
        docs = vector_store.get_all_documents()
        
        health_status['services']['vector_store'] = {
            'status': 'healthy',
            'message': f'Vector store initialized with {len(docs)} documents'
        }
        logger.debug("Vector store health check: OK")
        
    except Exception as e:
        health_status['services']['vector_store'] = {
            'status': 'unhealthy',
            'message': f'Vector store check failed: {str(e)}'
        }
        overall_healthy = False
        logger.error(f"Vector store health check failed: {str(e)}")
    
    # Set overall status
    if overall_healthy:
        health_status['status'] = 'healthy'
    elif any(svc['status'] == 'unhealthy' for svc in health_status['services'].values()):
        health_status['status'] = 'unhealthy'
    else:
        health_status['status'] = 'degraded'
    
    # Add timestamp
    from datetime import datetime
    health_status['timestamp'] = datetime.utcnow().isoformat()
    
    # Determine HTTP status code
    if health_status['status'] == 'healthy':
        status_code = 200
    elif health_status['status'] == 'degraded':
        status_code = 200  # Still operational
    else:
        status_code = 503  # Service unavailable
    
    return jsonify(health_status), status_code
