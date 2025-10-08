"""
PII Redaction Service

Provides comprehensive PII detection and redaction functionality.
Detects and redacts emails, phone numbers, and SSNs from text content.
"""

import re
import hashlib
from typing import List, Dict, Any, Tuple


class RedactionMatch:
    """
    Represents a single PII redaction match.
    
    Attributes:
        type: Type of PII (email, phone, ssn)
        value: Original PII value
        start: Start position in text
        end: End position in text
        hash: SHA-256 hash of the value
    """
    
    def __init__(self, match_type: str, value: str, start: int, end: int):
        """
        Initialize RedactionMatch.
        
        Args:
            match_type: Type of PII (email, phone, ssn)
            value: Original PII value
            start: Start position in text
            end: End position in text
        """
        self.type = match_type
        self.value = value
        self.start = start
        self.end = end
        self.hash = self._hash_value(value)
    
    def _hash_value(self, value: str) -> str:
        """
        Generate SHA-256 hash of a value.
        
        Args:
            value: String to hash
            
        Returns:
            Hexadecimal hash string
        """
        return hashlib.sha256(value.encode('utf-8')).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary.
        
        Returns:
            Dictionary representation
        """
        return {
            'type': self.type,
            'value': self.value,
            'start': self.start,
            'end': self.end,
            'hash': self.hash
        }


class RedactionResult:
    """
    Result of PII redaction operation.
    
    Attributes:
        redacted_text: Text with PII redacted
        matches: List of RedactionMatch objects
        redaction_count: Total number of redactions
    """
    
    def __init__(self, redacted_text: str, matches: List[RedactionMatch]):
        """
        Initialize RedactionResult.
        
        Args:
            redacted_text: Text with PII redacted
            matches: List of RedactionMatch objects
        """
        self.redacted_text = redacted_text
        self.matches = matches
        self.redaction_count = len(matches)


# PII detection patterns
PII_PATTERNS = {
    # Email: user@domain.com
    'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
    
    # Phone: Various formats including (555) 123-4567, 555-123-4567, 555.123.4567, 5551234567
    'phone': re.compile(r'(\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'),
    
    # SSN: 123-45-6789 or 123 45 6789 or 123456789
    'ssn': re.compile(r'\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b'),
}

# Redaction labels
REDACTION_LABELS = {
    'email': '[REDACTED_EMAIL]',
    'phone': '[REDACTED_PHONE]',
    'ssn': '[REDACTED_SSN]',
}


def redact_pii(text: str) -> RedactionResult:
    """
    Redact all PII from text content.
    
    Detects and replaces emails, phone numbers, and SSNs with redaction labels.
    Maintains audit trail with hashed original values.
    
    Args:
        text: Input text to redact
        
    Returns:
        RedactionResult containing redacted text and match details
    """
    redacted_text = text
    all_matches: List[RedactionMatch] = []
    
    # Process each PII type
    for pii_type, pattern in PII_PATTERNS.items():
        # Find all matches for this pattern
        temp_matches: List[RedactionMatch] = []
        
        for match in pattern.finditer(text):
            value = match.group(0)
            start = match.start()
            end = match.end()
            
            temp_matches.append(RedactionMatch(pii_type, value, start, end))
        
        # Sort matches by position (descending) to avoid offset issues
        temp_matches.sort(key=lambda m: m.start, reverse=True)
        
        # Apply redactions from end to beginning
        for match in temp_matches:
            label = REDACTION_LABELS[pii_type]
            before = redacted_text[:match.start]
            after = redacted_text[match.end:]
            redacted_text = before + label + after
            
            # Update end position to reflect new length
            match.end = match.start + len(label)
            
            all_matches.append(match)
    
    # Sort all matches by original position
    all_matches.sort(key=lambda m: m.start)
    
    return RedactionResult(redacted_text, all_matches)


def contains_pii(text: str) -> bool:
    """
    Check if text contains any PII.
    
    Args:
        text: Text to check
        
    Returns:
        True if PII is found, False otherwise
    """
    for pattern in PII_PATTERNS.values():
        if pattern.search(text):
            return True
    return False


def get_pii_statistics(text: str) -> Dict[str, int]:
    """
    Get statistics about PII in text.
    
    Args:
        text: Text to analyze
        
    Returns:
        Dictionary with counts for each PII type
    """
    stats = {
        'email': 0,
        'phone': 0,
        'ssn': 0,
    }
    
    for pii_type, pattern in PII_PATTERNS.items():
        matches = pattern.findall(text)
        stats[pii_type] = len(matches)
    
    return stats


def verify_redaction(original_text: str, redacted_text: str) -> Tuple[bool, List[str]]:
    """
    Verify that redaction is complete.
    
    Args:
        original_text: Original text before redaction
        redacted_text: Text after redaction
        
    Returns:
        Tuple of (is_complete, remaining_pii_list)
    """
    remaining_pii: List[str] = []
    
    # Check for any remaining PII patterns
    for pii_type, pattern in PII_PATTERNS.items():
        matches = pattern.findall(redacted_text)
        if matches:
            remaining_pii.extend([f"{pii_type}: {match}" for match in matches])
    
    is_complete = len(remaining_pii) == 0
    
    return is_complete, remaining_pii
