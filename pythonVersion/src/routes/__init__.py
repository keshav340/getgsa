"""Routes package initialization"""
from .ingest import ingest_bp
from .analyze import analyze_bp
from .health import health_bp

__all__ = ['ingest_bp', 'analyze_bp', 'health_bp']
