"""
AI Service Module

Handles all interactions with Ollama LLM for document classification,
field extraction, compliance checking, and report generation.
"""

import json
import requests
from typing import Dict, Any, List, Optional
from config.settings import Config
from src.utils.logger import logger
from src.middleware.error_handler import AppError


class ClassificationResult:
    """
    Result of document classification.
    
    Attributes:
        document_type: Classified document type
        confidence: Classification confidence score (0-1)
        reasoning: Explanation of classification
        should_abstain: Whether to abstain due to low confidence
    """
    
    def __init__(self, document_type: str, confidence: float, 
                 reasoning: str, should_abstain: bool = False):
        """
        Initialize ClassificationResult.
        
        Args:
            document_type: Classified document type
            confidence: Classification confidence score
            reasoning: Explanation of classification
            should_abstain: Whether to abstain
        """
        self.document_type = document_type
        self.confidence = confidence
        self.reasoning = reasoning
        self.should_abstain = should_abstain


class FieldExtractionResult:
    """
    Result of field extraction from document.
    
    Attributes:
        fields: Dictionary of extracted fields
        confidence: Extraction confidence score
        extracted_count: Number of successfully extracted fields
    """
    
    def __init__(self, fields: Dict[str, Any], confidence: float, extracted_count: int):
        """
        Initialize FieldExtractionResult.
        
        Args:
            fields: Dictionary of extracted fields
            confidence: Extraction confidence score
            extracted_count: Number of extracted fields
        """
        self.fields = fields
        self.confidence = confidence
        self.extracted_count = extracted_count


class ChecklistItem:
    """
    Single item in compliance checklist.
    
    Attributes:
        requirement: Requirement description
        status: Compliance status (compliant, non_compliant, needs_review)
        evidence: Supporting evidence from document
        rule_id: Associated GSA rule ID
        severity: Severity level (critical, high, medium, low)
    """
    
    def __init__(self, requirement: str, status: str, evidence: str, 
                 rule_id: str, severity: str):
        """
        Initialize ChecklistItem.
        
        Args:
            requirement: Requirement description
            status: Compliance status
            evidence: Supporting evidence
            rule_id: GSA rule ID
            severity: Severity level
        """
        self.requirement = requirement
        self.status = status
        self.evidence = evidence
        self.rule_id = rule_id
        self.severity = severity
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'requirement': self.requirement,
            'status': self.status,
            'evidence': self.evidence,
            'ruleId': self.rule_id,
            'severity': self.severity
        }


def call_ollama(prompt: str, system_prompt: Optional[str] = None) -> str:
    """
    Call Ollama API for text generation.
    
    Makes HTTP request to local Ollama instance for LLM inference.
    
    Args:
        prompt: User prompt text
        system_prompt: Optional system prompt for context
        
    Returns:
        Generated text response
        
    Raises:
        AppError: If API call fails
    """
    try:
        # Prepare request payload
        payload = {
            'model': Config.OLLAMA_MODEL,
            'prompt': prompt,
            'stream': False,
            'options': {
                'temperature': 0.1,  # Low temperature for deterministic outputs
                'top_p': 0.9,
            }
        }
        
        if system_prompt:
            payload['system'] = system_prompt
        
        # Make API request
        response = requests.post(
            f"{Config.OLLAMA_BASE_URL}/api/generate",
            json=payload,
            timeout=Config.OLLAMA_TIMEOUT
        )
        
        # Check for errors
        response.raise_for_status()
        
        # Parse response
        result = response.json()
        return result.get('response', '')
        
    except requests.exceptions.ConnectionError:
        logger.error("Cannot connect to Ollama service")
        raise AppError(
            503,
            "AI service unavailable. Please ensure Ollama is running."
        )
    except requests.exceptions.Timeout:
        logger.error("Ollama request timed out")
        raise AppError(
            504,
            "AI service timeout. Request took too long to process."
        )
    except Exception as e:
        logger.error(f"Ollama API call failed: {str(e)}")
        raise AppError(500, "Failed to process AI request")


def classify_document(text: str) -> ClassificationResult:
    """
    Classify document type using LLM.
    
    Classifies into: company_profile, past_performance, pricing_sheet, or unknown.
    
    Args:
        text: Document text content
        
    Returns:
        ClassificationResult with classification details
    """
    system_prompt = (
        "You are an expert document classifier for government contracting. "
        "Your task is to classify documents into one of these categories: "
        "company_profile, past_performance, pricing_sheet, or unknown. "
        "Respond ONLY with a JSON object in this exact format:\n"
        "{\n"
        '  "documentType": "category",\n'
        '  "confidence": 0.0-1.0,\n'
        '  "reasoning": "brief explanation"\n'
        "}"
    )
    
    # Limit text to first 3000 characters for classification
    text_sample = text[:3000]
    
    prompt = (
        f"Classify the following document. If confidence is below {Config.CONFIDENCE_THRESHOLD}, "
        f"set documentType to \"unknown\".\n\n"
        f"Document content:\n{text_sample}\n\n"
        f"Respond with JSON only:"
    )
    
    try:
        # Call Ollama
        response = call_ollama(prompt, system_prompt)
        
        # Extract JSON from response
        # LLMs sometimes add extra text, so we need to find the JSON block
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start == -1 or json_end == 0:
            raise ValueError("No JSON found in response")
        
        json_str = response[json_start:json_end]
        result = json.loads(json_str)
        
        # Extract values with defaults
        document_type = result.get('documentType', 'unknown')
        confidence = float(result.get('confidence', 0))
        reasoning = result.get('reasoning', 'No reasoning provided')
        
        # Check if we should abstain
        should_abstain = confidence < Config.CONFIDENCE_THRESHOLD
        
        logger.info(f"Document classified as: {document_type} (confidence: {confidence})")
        
        return ClassificationResult(
            document_type=document_type,
            confidence=confidence,
            reasoning=reasoning,
            should_abstain=should_abstain
        )
        
    except Exception as e:
        logger.error(f"Document classification failed: {str(e)}")
        
        # Return unknown classification on error
        return ClassificationResult(
            document_type='unknown',
            confidence=0.0,
            reasoning=f'Classification failed due to error: {str(e)}',
            should_abstain=True
        )


def extract_fields(text: str, document_type: str) -> FieldExtractionResult:
    """
    Extract structured fields from document based on type.
    
    Args:
        text: Document text content
        document_type: Type of document
        
    Returns:
        FieldExtractionResult with extracted fields
    """
    # Define fields to extract based on document type
    field_definitions = {
        'company_profile': {
            'fields': ['UEI', 'DUNS', 'company_name', 'NAICS_codes', 'cage_code'],
            'prompt': (
                "Extract the following fields from a company profile document:\n"
                "- UEI: 12-character alphanumeric Unique Entity Identifier\n"
                "- DUNS: 9-digit legacy identifier\n"
                "- company_name: Official company name\n"
                "- NAICS_codes: Array of 6-digit NAICS codes\n"
                "- cage_code: Commercial and Government Entity Code\n\n"
                "Respond ONLY with JSON."
            )
        },
        'past_performance': {
            'fields': ['contract_number', 'client_name', 'contract_value', 'start_date', 'end_date', 'description'],
            'prompt': (
                "Extract the following fields from a past performance document:\n"
                "- contract_number: Contract identification number\n"
                "- client_name: Name of the contracting organization\n"
                "- contract_value: Total contract value in dollars (numeric)\n"
                "- start_date: Contract start date\n"
                "- end_date: Contract end date\n"
                "- description: Brief description of work performed\n\n"
                "Respond ONLY with JSON."
            )
        },
        'pricing_sheet': {
            'fields': ['labor_categories', 'rates', 'geographic_location', 'escalation_rate'],
            'prompt': (
                "Extract the following fields from a pricing sheet:\n"
                "- labor_categories: Array of labor category objects with title, education, experience\n"
                "- rates: Array of rate objects with category, hourly_rate, breakdown\n"
                "- geographic_location: Geographic area for rates\n"
                "- escalation_rate: Annual escalation percentage\n\n"
                "Respond ONLY with JSON."
            )
        }
    }
    
    # Check if we have field definitions for this document type
    if document_type not in field_definitions:
        return FieldExtractionResult(fields={}, confidence=0.0, extracted_count=0)
    
    definition = field_definitions[document_type]
    fields_list = definition['fields']
    system_prompt = definition['prompt']
    
    # Limit text to first 3000 characters
    text_sample = text[:3000]
    
    prompt = (
        f"Extract the specified fields from this document. For missing fields, use null.\n\n"
        f"Document content:\n{text_sample}\n\n"
        f"Respond with JSON containing these fields: {', '.join(fields_list)}"
    )
    
    try:
        # Call Ollama
        response = call_ollama(prompt, system_prompt)
        
        # Extract JSON from response
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start == -1 or json_end == 0:
            raise ValueError("No JSON found in response")
        
        json_str = response[json_start:json_end]
        fields = json.loads(json_str)
        
        # Count extracted fields (non-null, non-empty values)
        extracted_count = sum(
            1 for value in fields.values() 
            if value is not None and value != ''
        )
        
        # Calculate confidence as ratio of extracted fields
        confidence = extracted_count / len(fields_list) if fields_list else 0.0
        
        logger.info(f"Extracted {extracted_count}/{len(fields_list)} fields from {document_type}")
        
        return FieldExtractionResult(
            fields=fields,
            confidence=confidence,
            extracted_count=extracted_count
        )
        
    except Exception as e:
        logger.error(f"Field extraction failed: {str(e)}")
        return FieldExtractionResult(fields={}, confidence=0.0, extracted_count=0)


def generate_checklist(fields: Dict[str, Any], document_type: str, 
                      rules: List[Dict[str, Any]]) -> List[ChecklistItem]:
    """
    Generate compliance checklist based on extracted fields and rules.
    
    Args:
        fields: Extracted document fields
        document_type: Type of document
        rules: Relevant GSA rules
        
    Returns:
        List of ChecklistItem objects
    """
    # For simplicity, we'll create a basic checklist
    # In production, this would be more sophisticated with LLM analysis
    
    checklist = []
    
    # Check each rule against the extracted fields
    for rule in rules:
        rule_id = rule.get('id', 'UNKNOWN')
        rule_metadata = rule.get('metadata', {})
        rule_content = rule.get('content', '')
        
        title = rule_metadata.get('title', 'Compliance Requirement')
        severity = rule_metadata.get('severity', 'medium')
        
        # Basic compliance checking logic
        status = 'needs_review'
        evidence = 'Manual review required'
        
        # Rule R1: UEI Check
        if rule_id == 'R1' and document_type == 'company_profile':
            uei = fields.get('UEI', '')
            if uei and len(str(uei)) == 12:
                status = 'compliant'
                evidence = f"Valid UEI found: {uei}"
            elif uei:
                status = 'non_compliant'
                evidence = f"Invalid UEI format: {uei}"
            else:
                status = 'non_compliant'
                evidence = "UEI not found in document"
        
        # Rule R3: Contract Value Check
        elif rule_id == 'R3' and document_type == 'past_performance':
            contract_value = fields.get('contract_value')
            if contract_value:
                try:
                    # Try to extract numeric value
                    value_str = str(contract_value).replace('$', '').replace(',', '')
                    value = float(value_str)
                    if value >= 25000:
                        status = 'compliant'
                        evidence = f"Contract value ${value:,.2f} meets minimum threshold"
                    else:
                        status = 'non_compliant'
                        evidence = f"Contract value ${value:,.2f} below $25,000 minimum"
                except (ValueError, TypeError):
                    status = 'needs_review'
                    evidence = f"Could not parse contract value: {contract_value}"
        
        # Rule R4: Labor Categories Check
        elif rule_id == 'R4' and document_type == 'pricing_sheet':
            labor_cats = fields.get('labor_categories', [])
            if labor_cats and len(labor_cats) > 0:
                status = 'compliant'
                evidence = f"Found {len(labor_cats)} labor categories"
            else:
                status = 'non_compliant'
                evidence = "No labor categories specified"
        
        checklist_item = ChecklistItem(
            requirement=title,
            status=status,
            evidence=evidence,
            rule_id=rule_id,
            severity=severity
        )
        
        checklist.append(checklist_item)
    
    logger.info(f"Generated checklist with {len(checklist)} items")
    return checklist


def generate_negotiation_brief(checklist: List[ChecklistItem], 
                               fields: Dict[str, Any],
                               document_type: str) -> str:
    """
    Generate negotiation brief based on compliance checklist.
    
    Args:
        checklist: Compliance checklist items
        fields: Extracted fields
        document_type: Type of document
        
    Returns:
        Negotiation brief as formatted text
    """
    # Count compliance status
    compliant = sum(1 for item in checklist if item.status == 'compliant')
    non_compliant = sum(1 for item in checklist if item.status == 'non_compliant')
    needs_review = sum(1 for item in checklist if item.status == 'needs_review')
    
    # Build brief
    brief_parts = [
        "# GSA Compliance Negotiation Brief\n",
        f"\n## Document Summary",
        f"- Document Type: {document_type.replace('_', ' ').title()}",
        f"- Total Requirements Checked: {len(checklist)}",
        f"- Compliant: {compliant}",
        f"- Non-Compliant: {non_compliant}",
        f"- Needs Review: {needs_review}\n",
        "\n## Key Findings\n"
    ]
    
    # Add non-compliant items
    if non_compliant > 0:
        brief_parts.append("\n### Critical Issues (Non-Compliant):\n")
        for item in checklist:
            if item.status == 'non_compliant':
                brief_parts.append(f"- **{item.requirement}** ({item.severity} severity)")
                brief_parts.append(f"  - Evidence: {item.evidence}")
                brief_parts.append(f"  - Rule: {item.rule_id}\n")
    
    # Add items needing review
    if needs_review > 0:
        brief_parts.append("\n### Items Requiring Manual Review:\n")
        for item in checklist:
            if item.status == 'needs_review':
                brief_parts.append(f"- {item.requirement}")
                brief_parts.append(f"  - {item.evidence}\n")
    
    # Recommendation
    brief_parts.append("\n## Recommendation\n")
    if non_compliant > 0:
        brief_parts.append("⚠️ **DO NOT PROCEED** - Critical compliance issues identified. "
                         "Address non-compliant items before negotiation.")
    elif needs_review > 0:
        brief_parts.append("⚠️ **PROCEED WITH CAUTION** - Manual review required for some items. "
                         "Verify before final negotiation.")
    else:
        brief_parts.append("✅ **PROCEED** - All checked requirements are compliant. "
                         "Ready for negotiation.")
    
    return '\n'.join(brief_parts)


def generate_client_email(checklist: List[ChecklistItem], company_name: str) -> str:
    """
    Generate client email based on compliance checklist.
    
    Args:
        checklist: Compliance checklist items
        company_name: Client company name
        
    Returns:
        Client email as formatted text
    """
    # Count issues
    non_compliant = [item for item in checklist if item.status == 'non_compliant']
    needs_review = [item for item in checklist if item.status == 'needs_review']
    
    email_parts = [
        f"Subject: GSA Compliance Review - {company_name}\n",
        f"Dear {company_name} Team,\n",
        "Thank you for submitting your documentation for GSA compliance review. "
        "We have completed our initial analysis and would like to share our findings.\n"
    ]
    
    # Add issues if any
    if non_compliant:
        email_parts.append("\n**Critical Items Requiring Attention:**\n")
        for item in non_compliant:
            email_parts.append(f"- {item.requirement}: {item.evidence}")
    
    if needs_review:
        email_parts.append("\n**Items Needing Clarification:**\n")
        for item in needs_review:
            email_parts.append(f"- {item.requirement}: {item.evidence}")
    
    # Closing
    if non_compliant or needs_review:
        email_parts.append("\nPlease address these items and resubmit your documentation. "
                         "We're here to help if you have any questions.")
    else:
        email_parts.append("\nCongratulations! Your documentation meets all GSA compliance requirements. "
                         "We're ready to proceed with the next steps.")
    
    email_parts.append("\nBest regards,")
    email_parts.append("GSA Compliance Team")
    
    return '\n'.join(email_parts)
