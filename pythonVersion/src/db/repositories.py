"""
Database Repositories Module

Provides data access layer for all database operations.
Implements repository pattern for clean separation of concerns.
"""

import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.exc import SQLAlchemyError
from src.db.database import (
    get_db_session, 
    Document, 
    ParsedField, 
    Redaction, 
    AnalysisResult
)
from src.utils.logger import logger


class DocumentRepository:
    """
    Repository for Document model operations.
    
    Handles all database operations related to document storage and retrieval.
    """
    
    @staticmethod
    def create(doc_data: Dict[str, Any]) -> Document:
        """
        Create a new document record.
        
        Args:
            doc_data: Dictionary containing document data
            
        Returns:
            Created Document instance
        """
        session = get_db_session()
        try:
            # Generate UUID if not provided
            doc_id = str(uuid.uuid4())
            
            document = Document(
                id=doc_id,
                request_id=doc_data['request_id'],
                filename=doc_data['filename'],
                file_type=doc_data['file_type'],
                file_size=doc_data['file_size'],
                original_hash=doc_data['original_hash'],
                redacted_content=doc_data.get('redacted_content'),
                document_metadata=doc_data.get('metadata')
            )
            
            session.add(document)
            session.commit()
            session.refresh(document)
            
            logger.info(f"Document created: {doc_id}")
            return document
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to create document: {str(e)}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def find_by_id(doc_id: str) -> Optional[Document]:
        """
        Find document by ID.
        
        Args:
            doc_id: Document UUID
            
        Returns:
            Document instance or None if not found
        """
        session = get_db_session()
        try:
            return session.query(Document).filter(Document.id == doc_id).first()
        finally:
            session.close()
    
    @staticmethod
    def find_by_request_id(request_id: str) -> List[Document]:
        """
        Find all documents by request ID.
        
        Args:
            request_id: Request UUID
            
        Returns:
            List of Document instances
        """
        session = get_db_session()
        try:
            return session.query(Document).filter(Document.request_id == request_id).all()
        finally:
            session.close()
    
    @staticmethod
    def update(doc_id: str, updates: Dict[str, Any]) -> None:
        """
        Update document fields.
        
        Args:
            doc_id: Document UUID
            updates: Dictionary of fields to update
        """
        session = get_db_session()
        try:
            session.query(Document).filter(Document.id == doc_id).update(updates)
            session.commit()
            logger.info(f"Document updated: {doc_id}")
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to update document: {str(e)}")
            raise
        finally:
            session.close()


class ParsedFieldRepository:
    """
    Repository for ParsedField model operations.
    
    Handles storage and retrieval of extracted document fields.
    """
    
    @staticmethod
    def create(field_data: Dict[str, Any]) -> ParsedField:
        """
        Create a new parsed field record.
        
        Args:
            field_data: Dictionary containing field data
            
        Returns:
            Created ParsedField instance
        """
        session = get_db_session()
        try:
            field = ParsedField(
                document_id=field_data['document_id'],
                field_name=field_data['field_name'],
                field_value=field_data['field_value'],
                confidence=field_data.get('confidence')
            )
            
            session.add(field)
            session.commit()
            session.refresh(field)
            
            return field
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to create parsed field: {str(e)}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def find_by_document_id(document_id: str) -> List[ParsedField]:
        """
        Find all parsed fields for a document.
        
        Args:
            document_id: Document UUID
            
        Returns:
            List of ParsedField instances
        """
        session = get_db_session()
        try:
            return session.query(ParsedField).filter(
                ParsedField.document_id == document_id
            ).all()
        finally:
            session.close()
    
    @staticmethod
    def bulk_create(fields_data: List[Dict[str, Any]]) -> None:
        """
        Bulk create parsed field records.
        
        Args:
            fields_data: List of dictionaries containing field data
        """
        session = get_db_session()
        try:
            fields = [
                ParsedField(
                    document_id=field['document_id'],
                    field_name=field['field_name'],
                    field_value=field['field_value'],
                    confidence=field.get('confidence')
                )
                for field in fields_data
            ]
            
            session.bulk_save_objects(fields)
            session.commit()
            
            logger.info(f"Bulk created {len(fields)} parsed fields")
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to bulk create parsed fields: {str(e)}")
            raise
        finally:
            session.close()


class RedactionRepository:
    """
    Repository for Redaction model operations.
    
    Handles storage and retrieval of PII redaction records.
    """
    
    @staticmethod
    def create(redaction_data: Dict[str, Any]) -> Redaction:
        """
        Create a new redaction record.
        
        Args:
            redaction_data: Dictionary containing redaction data
            
        Returns:
            Created Redaction instance
        """
        session = get_db_session()
        try:
            redaction = Redaction(
                document_id=redaction_data['document_id'],
                redaction_type=redaction_data['redaction_type'],
                original_value_hash=redaction_data['original_value_hash'],
                position_start=redaction_data.get('position_start'),
                position_end=redaction_data.get('position_end')
            )
            
            session.add(redaction)
            session.commit()
            session.refresh(redaction)
            
            return redaction
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to create redaction: {str(e)}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def find_by_document_id(document_id: str) -> List[Redaction]:
        """
        Find all redactions for a document.
        
        Args:
            document_id: Document UUID
            
        Returns:
            List of Redaction instances
        """
        session = get_db_session()
        try:
            return session.query(Redaction).filter(
                Redaction.document_id == document_id
            ).all()
        finally:
            session.close()
    
    @staticmethod
    def bulk_create(redactions_data: List[Dict[str, Any]]) -> None:
        """
        Bulk create redaction records.
        
        Args:
            redactions_data: List of dictionaries containing redaction data
        """
        session = get_db_session()
        try:
            redactions = [
                Redaction(
                    document_id=red['document_id'],
                    redaction_type=red['redaction_type'],
                    original_value_hash=red['original_value_hash'],
                    position_start=red.get('position_start'),
                    position_end=red.get('position_end')
                )
                for red in redactions_data
            ]
            
            session.bulk_save_objects(redactions)
            session.commit()
            
            logger.info(f"Bulk created {len(redactions)} redactions")
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to bulk create redactions: {str(e)}")
            raise
        finally:
            session.close()


class AnalysisRepository:
    """
    Repository for AnalysisResult model operations.
    
    Handles storage and retrieval of document analysis results.
    """
    
    @staticmethod
    def create(analysis_data: Dict[str, Any]) -> AnalysisResult:
        """
        Create a new analysis result record.
        
        Args:
            analysis_data: Dictionary containing analysis data
            
        Returns:
            Created AnalysisResult instance
        """
        session = get_db_session()
        try:
            analysis = AnalysisResult(
                id=analysis_data['id'],
                request_id=analysis_data['request_id'],
                document_classification=analysis_data.get('document_classification'),
                classification_confidence=analysis_data.get('classification_confidence'),
                checklist_items=analysis_data.get('checklist_items'),
                negotiation_brief=analysis_data.get('negotiation_brief'),
                client_email=analysis_data.get('client_email'),
                rule_citations=analysis_data.get('rule_citations'),
                status=analysis_data.get('status', 'pending'),
                error_message=analysis_data.get('error_message')
            )
            
            session.add(analysis)
            session.commit()
            session.refresh(analysis)
            
            logger.info(f"Analysis result created: {analysis.id}")
            return analysis
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to create analysis result: {str(e)}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def find_by_id(analysis_id: str) -> Optional[AnalysisResult]:
        """
        Find analysis result by ID.
        
        Args:
            analysis_id: Analysis UUID
            
        Returns:
            AnalysisResult instance or None if not found
        """
        session = get_db_session()
        try:
            return session.query(AnalysisResult).filter(
                AnalysisResult.id == analysis_id
            ).first()
        finally:
            session.close()
    
    @staticmethod
    def find_by_request_id(request_id: str) -> List[AnalysisResult]:
        """
        Find all analysis results by request ID.
        
        Args:
            request_id: Request UUID
            
        Returns:
            List of AnalysisResult instances
        """
        session = get_db_session()
        try:
            return session.query(AnalysisResult).filter(
                AnalysisResult.request_id == request_id
            ).all()
        finally:
            session.close()
    
    @staticmethod
    def update(analysis_id: str, updates: Dict[str, Any]) -> None:
        """
        Update analysis result fields.
        
        Args:
            analysis_id: Analysis UUID
            updates: Dictionary of fields to update
        """
        session = get_db_session()
        try:
            session.query(AnalysisResult).filter(
                AnalysisResult.id == analysis_id
            ).update(updates)
            session.commit()
            logger.info(f"Analysis result updated: {analysis_id}")
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Failed to update analysis result: {str(e)}")
            raise
        finally:
            session.close()
