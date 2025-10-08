"""
Database Module

Defines database models and connection management using SQLAlchemy.
Creates all necessary tables for document storage, redactions, and analysis results.
"""

from datetime import datetime
from pathlib import Path
from sqlalchemy import create_engine, Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, scoped_session
from config.settings import Config
from src.utils.logger import logger

# Create Base class for models
Base = declarative_base()

# Database engine and session
engine = None
Session = None


class Document(Base):
    """
    Document model for storing uploaded document metadata.
    
    Stores original document information, file details, and redacted content.
    """
    __tablename__ = 'documents'
    
    # Primary key and identifiers
    id = Column(String(36), primary_key=True)
    request_id = Column(String(36), nullable=False, index=True)
    
    # File information
    filename = Column(String(255), nullable=False)
    file_type = Column(String(100), nullable=False)
    file_size = Column(Integer, nullable=False)
    
    # Content and hashing
    original_hash = Column(String(64), nullable=False)  # SHA-256 hash
    redacted_content = Column(Text, nullable=True)
    document_metadata = Column(Text, nullable=True)  # JSON string
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    parsed_fields = relationship('ParsedField', back_populates='document', cascade='all, delete-orphan')
    redactions = relationship('Redaction', back_populates='document', cascade='all, delete-orphan')


class ParsedField(Base):
    """
    Parsed field model for storing extracted document fields.
    
    Stores individual field-value pairs extracted from documents with confidence scores.
    """
    __tablename__ = 'parsed_fields'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String(36), ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Field information
    field_name = Column(String(255), nullable=False)
    field_value = Column(Text, nullable=False)
    confidence = Column(Float, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    document = relationship('Document', back_populates='parsed_fields')


class Redaction(Base):
    """
    Redaction model for tracking PII redactions.
    
    Stores information about redacted PII including type, position, and hash.
    """
    __tablename__ = 'redactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String(36), ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Redaction information
    redaction_type = Column(String(50), nullable=False)  # email, phone, ssn
    original_value_hash = Column(String(64), nullable=False)  # SHA-256 hash
    position_start = Column(Integer, nullable=True)
    position_end = Column(Integer, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    document = relationship('Document', back_populates='redactions')


class AnalysisResult(Base):
    """
    Analysis result model for storing document analysis outcomes.
    
    Stores classification, compliance checklist, and generated reports.
    """
    __tablename__ = 'analysis_results'
    
    # Primary key and identifiers
    id = Column(String(36), primary_key=True)
    request_id = Column(String(36), nullable=False, index=True)
    
    # Classification results
    document_classification = Column(String(100), nullable=True)
    classification_confidence = Column(Float, nullable=True)
    
    # Analysis outputs (JSON strings)
    checklist_items = Column(Text, nullable=True)
    negotiation_brief = Column(Text, nullable=True)
    client_email = Column(Text, nullable=True)
    rule_citations = Column(Text, nullable=True)
    
    # Status tracking
    status = Column(String(50), nullable=False, default='pending')  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def init_database():
    """
    Initialize database connection and create all tables.
    
    Creates the database file if it doesn't exist and sets up all tables.
    """
    global engine, Session
    
    try:
        # Ensure database directory exists
        db_path = Path(Config.DATABASE_PATH)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create engine with proper configuration
        engine = create_engine(
            Config.SQLALCHEMY_DATABASE_URI,
            echo=False,  # Set to True for SQL query logging
            pool_pre_ping=True,  # Verify connections before using
        )
        
        # Create session factory
        session_factory = sessionmaker(bind=engine)
        Session = scoped_session(session_factory)
        
        # Create all tables
        Base.metadata.create_all(engine)
        
        logger.info(f"Database initialized successfully at {Config.DATABASE_PATH}")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise


def get_db_session():
    """
    Get a database session.
    
    Returns:
        SQLAlchemy session instance
    """
    if Session is None:
        init_database()
    return Session()


def close_db_session():
    """Close and cleanup database session"""
    if Session:
        Session.remove()
