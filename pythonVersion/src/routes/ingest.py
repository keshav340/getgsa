"""
Ingest Route

Handles document upload, parsing, PII redaction, and storage.
Main endpoint: POST /api/ingest
"""

import hashlib
import uuid
import json
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from src.services import (
    parse_document,
    validate_document_size,
    validate_file_type,
    sanitize_filename,
    redact_pii
)
from src.db import DocumentRepository, RedactionRepository
from src.middleware.error_handler import AppError
from src.utils.logger import logger

# Create Blueprint for ingest routes
ingest_bp = Blueprint('ingest', __name__)


@ingest_bp.route('', methods=['POST'])
def ingest_document():
    """
    Handle document upload and ingestion.
    
    Workflow:
    1. Validate file upload
    2. Parse document (PDF/DOCX/TXT)
    3. Redact PII (emails, phones, SSNs)
    4. Store in database
    5. Return summary
    
    Returns:
        JSON response with document summary and redaction statistics
    """
    try:
        # Check if file is present in request
        if 'document' not in request.files:
            raise AppError(400, 'No document provided')
        
        file = request.files['document']
        
        # Check if file has a filename
        if file.filename == '':
            raise AppError(400, 'No document selected')
        
        # Generate unique request ID for tracking
        request_id = str(uuid.uuid4())
        
        logger.info(f"Processing document ingestion: {file.filename}", extra={
            'request_id': request_id,
            'document_filename': file.filename,
            'content_type': file.content_type
        })
        
        # Read file into memory
        file_bytes = file.read()
        file_size = len(file_bytes)
        
        # Validate file size (default 10MB limit)
        validate_document_size(file_size)
        
        # Get and validate MIME type
        mime_type = file.content_type or 'application/octet-stream'
        validate_file_type(mime_type)
        
        # Sanitize filename for safe storage
        original_filename = file.filename
        sanitized_filename_str = sanitize_filename(original_filename)
        
        # Parse document to extract text
        logger.info(f"Parsing document: {sanitized_filename_str}")
        parsed = parse_document(file_bytes, mime_type)
        
        # Generate hash of original content for integrity checking
        original_hash = hashlib.sha256(parsed.text.encode('utf-8')).hexdigest()
        
        # Redact PII from text
        logger.info(f"Redacting PII from document: {sanitized_filename_str}")
        redaction_result = redact_pii(parsed.text)
        
        # Store document in database
        logger.info(f"Storing document in database: {sanitized_filename_str}")
        document = DocumentRepository.create({
            'request_id': request_id,
            'filename': sanitized_filename_str,
            'file_type': mime_type,
            'file_size': file_size,
            'original_hash': original_hash,
            'redacted_content': redaction_result.redacted_text,
            'metadata': json.dumps(parsed.metadata or {})
        })
        
        # Store redaction records for audit trail
        if redaction_result.matches:
            redaction_data = [
                {
                    'document_id': document.id,
                    'redaction_type': match.type,
                    'original_value_hash': match.hash,
                    'position_start': match.start,
                    'position_end': match.end
                }
                for match in redaction_result.matches
            ]
            RedactionRepository.bulk_create(redaction_data)
        
        # Count redactions by type
        redactions_by_type = {
            'email': sum(1 for m in redaction_result.matches if m.type == 'email'),
            'phone': sum(1 for m in redaction_result.matches if m.type == 'phone'),
            'ssn': sum(1 for m in redaction_result.matches if m.type == 'ssn'),
        }
        
        # Build response summary
        summary = {
            'documentId': document.id,
            'requestId': request_id,
            'filename': sanitized_filename_str,
            'fileSize': file_size,
            'fileType': mime_type,
            'pageCount': parsed.page_count,
            'redactionCount': redaction_result.redaction_count,
            'redactionsByType': redactions_by_type,
            'textLength': len(redaction_result.redacted_text),
            'processedAt': document.created_at.isoformat()
        }
        
        logger.info(f"Document ingested successfully: {document.id}", extra={
            'request_id': request_id,
            'document_id': document.id,
            'redaction_count': redaction_result.redaction_count
        })
        
        # Return success response
        return jsonify({
            'status': 'success',
            'message': 'Document ingested and redacted successfully',
            'data': summary
        }), 200
        
    except AppError:
        # Re-raise AppError to be handled by error handler
        raise
    except Exception as e:
        # Log unexpected errors
        logger.exception(f"Unexpected error during ingestion: {str(e)}")
        raise AppError(500, f"Failed to ingest document: {str(e)}")
