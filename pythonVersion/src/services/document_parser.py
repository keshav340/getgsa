"""
Document Parser Service

Handles parsing of various document formats (PDF, DOCX, TXT).
Extracts text content and metadata from uploaded files.
"""

import io
from typing import Dict, Any, BinaryIO
from PyPDF2 import PdfReader
from docx import Document as DocxDocument
from src.middleware.error_handler import AppError
from src.utils.logger import logger


class ParsedDocument:
    """
    Container for parsed document data.
    
    Attributes:
        text: Extracted text content
        page_count: Number of pages (for PDFs)
        metadata: Additional document metadata
    """
    
    def __init__(self, text: str, page_count: int = None, metadata: Dict[str, Any] = None):
        """
        Initialize ParsedDocument.
        
        Args:
            text: Extracted text content
            page_count: Number of pages
            metadata: Additional metadata
        """
        self.text = text
        self.page_count = page_count
        self.metadata = metadata or {}


def parse_pdf(file_bytes: bytes) -> ParsedDocument:
    """
    Parse PDF document and extract text.
    
    Args:
        file_bytes: PDF file contents as bytes
        
    Returns:
        ParsedDocument with extracted text and metadata
        
    Raises:
        AppError: If PDF parsing fails
    """
    try:
        # Create a BytesIO object from bytes
        pdf_file = io.BytesIO(file_bytes)
        
        # Read PDF
        reader = PdfReader(pdf_file)
        
        # Extract text from all pages
        text_parts = []
        for page in reader.pages:
            text_parts.append(page.extract_text())
        
        text = '\n'.join(text_parts)
        page_count = len(reader.pages)
        
        # Extract metadata
        metadata = {}
        if reader.metadata:
            metadata = {
                'title': reader.metadata.get('/Title', ''),
                'author': reader.metadata.get('/Author', ''),
                'subject': reader.metadata.get('/Subject', ''),
                'creator': reader.metadata.get('/Creator', ''),
            }
        
        logger.info(f"Successfully parsed PDF with {page_count} pages")
        
        return ParsedDocument(
            text=text,
            page_count=page_count,
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Failed to parse PDF: {str(e)}")
        raise AppError(400, f"Failed to parse PDF: {str(e)}")


def parse_docx(file_bytes: bytes) -> ParsedDocument:
    """
    Parse DOCX document and extract text.
    
    Args:
        file_bytes: DOCX file contents as bytes
        
    Returns:
        ParsedDocument with extracted text and metadata
        
    Raises:
        AppError: If DOCX parsing fails
    """
    try:
        # Create a BytesIO object from bytes
        docx_file = io.BytesIO(file_bytes)
        
        # Read DOCX
        doc = DocxDocument(docx_file)
        
        # Extract text from all paragraphs
        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        text = '\n'.join(text_parts)
        
        # Extract metadata from core properties
        metadata = {}
        if doc.core_properties:
            metadata = {
                'title': doc.core_properties.title or '',
                'author': doc.core_properties.author or '',
                'subject': doc.core_properties.subject or '',
                'created': str(doc.core_properties.created) if doc.core_properties.created else '',
            }
        
        logger.info(f"Successfully parsed DOCX with {len(doc.paragraphs)} paragraphs")
        
        return ParsedDocument(
            text=text,
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Failed to parse DOCX: {str(e)}")
        raise AppError(400, f"Failed to parse DOCX: {str(e)}")


def parse_txt(file_bytes: bytes) -> ParsedDocument:
    """
    Parse TXT document and extract text.
    
    Args:
        file_bytes: TXT file contents as bytes
        
    Returns:
        ParsedDocument with extracted text
        
    Raises:
        AppError: If TXT parsing fails
    """
    try:
        # Decode text with UTF-8
        text = file_bytes.decode('utf-8')
        
        metadata = {
            'encoding': 'utf-8',
            'size': len(file_bytes),
        }
        
        logger.info(f"Successfully parsed TXT with {len(text)} characters")
        
        return ParsedDocument(
            text=text,
            metadata=metadata
        )
        
    except UnicodeDecodeError:
        # Try with latin-1 encoding as fallback
        try:
            text = file_bytes.decode('latin-1')
            metadata = {'encoding': 'latin-1', 'size': len(file_bytes)}
            logger.info(f"Successfully parsed TXT with latin-1 encoding")
            return ParsedDocument(text=text, metadata=metadata)
        except Exception as e:
            logger.error(f"Failed to parse TXT: {str(e)}")
            raise AppError(400, f"Failed to parse TXT: {str(e)}")
    except Exception as e:
        logger.error(f"Failed to parse TXT: {str(e)}")
        raise AppError(400, f"Failed to parse TXT: {str(e)}")


def parse_document(file_bytes: bytes, mime_type: str) -> ParsedDocument:
    """
    Main document parser - routes to appropriate parser based on file type.
    
    Args:
        file_bytes: File contents as bytes
        mime_type: MIME type of the file
        
    Returns:
        ParsedDocument with extracted text and metadata
        
    Raises:
        AppError: If file type is unsupported or parsing fails
    """
    # Map MIME types to parser functions
    parsers = {
        'application/pdf': parse_pdf,
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': parse_docx,
        'application/msword': parse_docx,
        'text/plain': parse_txt,
    }
    
    parser = parsers.get(mime_type)
    
    if not parser:
        raise AppError(400, f"Unsupported file type: {mime_type}")
    
    return parser(file_bytes)


def validate_document_size(size: int, max_size_mb: int = 10) -> None:
    """
    Validate that document size is within limits.
    
    Args:
        size: File size in bytes
        max_size_mb: Maximum allowed size in megabytes
        
    Raises:
        AppError: If file size exceeds limit
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    
    if size > max_size_bytes:
        raise AppError(
            400,
            f"File size exceeds maximum allowed size of {max_size_mb}MB"
        )


def validate_file_type(mime_type: str) -> None:
    """
    Validate that file type is allowed.
    
    Args:
        mime_type: MIME type of the file
        
    Raises:
        AppError: If file type is not allowed
    """
    allowed_types = [
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/msword',
        'text/plain',
    ]
    
    if mime_type not in allowed_types:
        raise AppError(
            400,
            f"File type not allowed: {mime_type}. Allowed types: PDF, DOCX, TXT"
        )


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to remove dangerous characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path separators and other dangerous characters
    dangerous_chars = ['/', '\\', '..', '<', '>', ':', '"', '|', '?', '*']
    
    sanitized = filename
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '_')
    
    # Limit length
    if len(sanitized) > 255:
        name_parts = sanitized.rsplit('.', 1)
        if len(name_parts) == 2:
            name, ext = name_parts
            sanitized = name[:250] + '.' + ext
        else:
            sanitized = sanitized[:255]
    
    return sanitized
