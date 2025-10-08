"""
Analyze Route

Handles document analysis using AI and RAG.
Main endpoint: POST /api/analyze
"""

import uuid
import json
from flask import Blueprint, request, jsonify
from marshmallow import Schema, fields, ValidationError
from src.services import (
    classify_document,
    extract_fields,
    query_rules,
    generate_checklist,
    generate_negotiation_brief,
    generate_client_email
)
from src.db import DocumentRepository, AnalysisRepository
from src.middleware.error_handler import AppError
from src.utils.logger import logger

# Create Blueprint for analyze routes
analyze_bp = Blueprint('analyze', __name__)


# Request validation schema using Marshmallow
class AnalyzeRequestSchema(Schema):
    """Schema for validating analyze request payload"""
    request_id = fields.UUID(required=True)


@analyze_bp.route('', methods=['POST'])
def analyze_document():
    """
    Analyze ingested document using AI and RAG.
    
    Workflow:
    1. Validate request and retrieve document
    2. Classify document type using LLM
    3. Extract structured fields using LLM
    4. Query relevant GSA rules using RAG
    5. Generate compliance checklist
    6. Generate negotiation brief
    7. Generate client email
    8. Store and return results
    
    Returns:
        JSON response with comprehensive analysis results
    """
    try:
        # Validate request payload
        schema = AnalyzeRequestSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            raise AppError(400, f"Invalid request: {err.messages}")
        
        request_id = str(data['request_id'])
        analysis_id = str(uuid.uuid4())
        
        logger.info(f"Starting document analysis", extra={
            'request_id': request_id,
            'analysis_id': analysis_id
        })
        
        # Retrieve documents for this request
        documents = DocumentRepository.find_by_request_id(request_id)
        
        if not documents:
            raise AppError(404, f"No documents found for request_id: {request_id}")
        
        # For now, analyze the first document (can be extended for multiple documents)
        document = documents[0]
        redacted_text = document.redacted_content or ''
        
        if not redacted_text:
            raise AppError(400, "Document has no content to analyze")
        
        # Create initial analysis record
        AnalysisRepository.create({
            'id': analysis_id,
            'request_id': request_id,
            'document_classification': None,
            'classification_confidence': None,
            'checklist_items': None,
            'negotiation_brief': None,
            'client_email': None,
            'rule_citations': None,
            'status': 'processing',
            'error_message': None
        })
        
        # Step 1: Classify document using AI
        logger.info(f"Classifying document", extra={'analysis_id': analysis_id})
        classification = classify_document(redacted_text)
        
        # Update with classification results
        AnalysisRepository.update(analysis_id, {
            'document_classification': classification.document_type,
            'classification_confidence': classification.confidence
        })
        
        # Check if classification confidence is too low (abstention)
        if classification.should_abstain:
            logger.warning(f"Classification confidence too low, abstaining", extra={
                'analysis_id': analysis_id,
                'confidence': classification.confidence
            })
            
            AnalysisRepository.update(analysis_id, {
                'status': 'completed_with_warnings',
                'error_message': f'Low confidence classification: {classification.reasoning}'
            })
            
            return jsonify({
                'status': 'success',
                'message': 'Analysis completed with warnings',
                'data': {
                    'analysisId': analysis_id,
                    'requestId': request_id,
                    'classification': {
                        'documentType': classification.document_type,
                        'confidence': classification.confidence,
                        'reasoning': classification.reasoning,
                        'abstained': True
                    },
                    'warning': 'Classification confidence too low for detailed analysis'
                }
            }), 200
        
        # Step 2: Extract structured fields from document
        logger.info(f"Extracting fields", extra={
            'analysis_id': analysis_id,
            'document_type': classification.document_type
        })
        field_extraction = extract_fields(redacted_text, classification.document_type)
        
        # Step 3: Query relevant GSA rules using RAG
        logger.info(f"Querying relevant rules", extra={'analysis_id': analysis_id})
        rule_query = f"{classification.document_type} compliance requirements {json.dumps(field_extraction.fields)}"
        relevant_rules = query_rules(rule_query, n_results=5)
        
        # Transform rules data for processing
        rules_data = [
            {
                'id': relevant_rules.ids[i],
                'content': relevant_rules.documents[i],
                'metadata': relevant_rules.metadatas[i]
            }
            for i in range(len(relevant_rules.ids))
        ]
        
        # Step 4: Generate compliance checklist
        logger.info(f"Generating compliance checklist", extra={'analysis_id': analysis_id})
        checklist = generate_checklist(
            field_extraction.fields,
            classification.document_type,
            rules_data
        )
        
        # Step 5: Generate negotiation brief
        logger.info(f"Generating negotiation brief", extra={'analysis_id': analysis_id})
        negotiation_brief = generate_negotiation_brief(
            checklist,
            field_extraction.fields,
            classification.document_type
        )
        
        # Step 6: Generate client email
        logger.info(f"Generating client email", extra={'analysis_id': analysis_id})
        company_name = field_extraction.fields.get('company_name', 'valued partner')
        client_email = generate_client_email(checklist, company_name)
        
        # Convert checklist to dictionaries for JSON serialization
        checklist_dicts = [item.to_dict() for item in checklist]
        
        # Update analysis with final results
        AnalysisRepository.update(analysis_id, {
            'checklist_items': json.dumps(checklist_dicts),
            'negotiation_brief': negotiation_brief,
            'client_email': client_email,
            'rule_citations': json.dumps(relevant_rules.ids),
            'status': 'completed'
        })
        
        logger.info(f"Document analysis completed successfully", extra={
            'analysis_id': analysis_id,
            'request_id': request_id
        })
        
        # Build comprehensive response
        response_data = {
            'analysisId': analysis_id,
            'requestId': request_id,
            'classification': {
                'documentType': classification.document_type,
                'confidence': classification.confidence,
                'reasoning': classification.reasoning
            },
            'extractedFields': {
                'fields': field_extraction.fields,
                'confidence': field_extraction.confidence,
                'count': field_extraction.extracted_count
            },
            'rag': {
                'rulesRetrieved': len(relevant_rules.ids),
                'ruleCitations': relevant_rules.ids,
                'rules': [
                    {
                        'id': rule['id'],
                        'title': rule['metadata'].get('title', ''),
                        'category': rule['metadata'].get('category', ''),
                        'severity': rule['metadata'].get('severity', '')
                    }
                    for rule in rules_data
                ]
            },
            'compliance': {
                'checklist': checklist_dicts,
                'compliantCount': sum(1 for item in checklist if item.status == 'compliant'),
                'nonCompliantCount': sum(1 for item in checklist if item.status == 'non_compliant'),
                'needsReviewCount': sum(1 for item in checklist if item.status == 'needs_review')
            },
            'outputs': {
                'negotiationBrief': negotiation_brief,
                'clientEmail': client_email
            },
            'processedAt': document.created_at.isoformat()
        }
        
        return jsonify({
            'status': 'success',
            'message': 'Document analyzed successfully',
            'data': response_data
        }), 200
        
    except AppError:
        # Re-raise AppError to be handled by error handler
        raise
    except Exception as e:
        # Log unexpected errors
        logger.exception(f"Unexpected error during analysis: {str(e)}")
        
        # Update analysis status if we have an analysis_id
        if 'analysis_id' in locals():
            try:
                AnalysisRepository.update(analysis_id, {
                    'status': 'failed',
                    'error_message': str(e)
                })
            except:
                pass  # Don't fail if we can't update status
        
        raise AppError(500, f"Failed to analyze document: {str(e)}")
