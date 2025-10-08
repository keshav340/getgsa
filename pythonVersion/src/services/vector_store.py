"""
Vector Store Service

Simple in-memory vector store for GSA rules retrieval.
Implements basic semantic search for compliance rule matching.
"""

from typing import List, Dict, Any
from src.utils.logger import logger


class VectorDocument:
    """
    Represents a document in the vector store.
    
    Attributes:
        id: Unique identifier
        content: Document text content
        metadata: Additional metadata
    """
    
    def __init__(self, doc_id: str, content: str, metadata: Dict[str, Any]):
        """
        Initialize VectorDocument.
        
        Args:
            doc_id: Unique identifier
            content: Document text content
            metadata: Additional metadata
        """
        self.id = doc_id
        self.content = content
        self.metadata = metadata


class QueryResult:
    """
    Result of a vector store query.
    
    Attributes:
        ids: List of document IDs
        documents: List of document contents
        metadatas: List of metadata dictionaries
        distances: List of distance scores
    """
    
    def __init__(self, ids: List[str], documents: List[str], 
                 metadatas: List[Dict[str, Any]], distances: List[float]):
        """
        Initialize QueryResult.
        
        Args:
            ids: List of document IDs
            documents: List of document contents
            metadatas: List of metadata dictionaries
            distances: List of distance scores
        """
        self.ids = ids
        self.documents = documents
        self.metadatas = metadatas
        self.distances = distances


class SimpleVectorStore:
    """
    Simple in-memory vector store with basic text matching.
    
    This is a lightweight implementation that uses keyword matching
    instead of true vector embeddings. Suitable for small rule sets.
    Can be upgraded to ChromaDB or Pinecone for production.
    """
    
    def __init__(self):
        """Initialize vector store with GSA rules."""
        self.documents: List[VectorDocument] = []
        self._initialize_gsa_rules()
    
    def _initialize_gsa_rules(self):
        """Load GSA compliance rules into the vector store."""
        # GSA compliance rules (from the original project)
        gsa_rules = [
            {
                'id': 'R1',
                'title': 'Unique Entity Identifier (UEI) Requirement',
                'content': (
                    'All vendors must provide a valid Unique Entity Identifier (UEI) in their company profile. '
                    'The UEI is a 12-character alphanumeric identifier assigned by SAM.gov. '
                    'Missing or invalid UEI is a critical compliance violation that must be flagged immediately. '
                    'Legacy DUNS numbers (9-digit numeric) are no longer accepted as primary identifiers but '
                    'may be present for reference.'
                ),
                'category': 'identification',
                'severity': 'critical',
            },
            {
                'id': 'R2',
                'title': 'NAICS Code to SIN Mapping',
                'content': (
                    'Each NAICS (North American Industry Classification System) code provided must map to '
                    'at least one valid Special Item Number (SIN). NAICS codes are 6-digit numeric codes that '
                    'classify business establishments. The mapping must be verified and duplicates should be '
                    'removed per the official GSA SIN to NAICS mapping table. Multiple NAICS codes may map to '
                    'the same SIN, but each unique SIN should only be listed once in the final output.'
                ),
                'category': 'classification',
                'severity': 'high',
            },
            {
                'id': 'R3',
                'title': 'Contract Value Threshold',
                'content': (
                    'All GSA contracts must be valued at $25,000 or more to be eligible for award. '
                    'Contracts below this threshold are not permitted under GSA regulations. '
                    'This is a mandatory minimum that cannot be waived or reduced.'
                ),
                'category': 'financial',
                'severity': 'critical',
            },
            {
                'id': 'R4',
                'title': 'Labor Category Requirements',
                'content': (
                    'All service contracts must specify labor categories with clear job titles, required '
                    'qualifications, and minimum experience requirements. Each labor category must include '
                    'education requirements, years of experience, certifications, and clearance levels if '
                    'applicable. Labor categories must be distinct and not overlap in responsibilities.'
                ),
                'category': 'labor',
                'severity': 'high',
            },
            {
                'id': 'R5',
                'title': 'PII Redaction Requirements',
                'content': (
                    'All personally identifiable information (PII) must be redacted from submitted documents '
                    'before processing. PII includes names, addresses, phone numbers, email addresses, '
                    'Social Security Numbers, and financial account information. Redaction must be complete '
                    'and irreversible. Partial redaction is not acceptable.'
                ),
                'category': 'security',
                'severity': 'critical',
            },
        ]
        
        # Convert to VectorDocument objects
        for rule in gsa_rules:
            doc = VectorDocument(
                doc_id=rule['id'],
                content=rule['content'],
                metadata={
                    'title': rule['title'],
                    'category': rule['category'],
                    'severity': rule['severity'],
                }
            )
            self.documents.append(doc)
        
        logger.info(f"Simple vector store initialized with {len(self.documents)} GSA rules")
    
    def query(self, query_text: str, n_results: int = 5) -> QueryResult:
        """
        Query the vector store using simple text matching.
        
        Performs keyword-based similarity scoring. For production use,
        consider upgrading to proper vector embeddings.
        
        Args:
            query_text: Query string
            n_results: Number of results to return
            
        Returns:
            QueryResult with matching documents
        """
        query_lower = query_text.lower()
        query_words = query_lower.split()
        
        # Score each document
        scored_docs = []
        for doc in self.documents:
            content_lower = doc.content.lower()
            title_lower = doc.metadata['title'].lower()
            
            # Calculate simple relevance score
            score = 0
            for word in query_words:
                # Weight title matches higher than content matches
                if word in title_lower:
                    score += 3
                if word in content_lower:
                    score += 2
            
            if score > 0:
                scored_docs.append((doc, score))
        
        # Sort by score (descending) and take top n_results
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        top_docs = scored_docs[:n_results]
        
        # If no matches found, return all rules with low scores
        if not top_docs:
            top_docs = [(doc, 1) for doc in self.documents[:n_results]]
        
        # Extract result components
        ids = [doc.id for doc, _ in top_docs]
        documents = [doc.content for doc, _ in top_docs]
        metadatas = [doc.metadata for doc, _ in top_docs]
        distances = [1 - (score / 10) for _, score in top_docs]  # Convert score to distance
        
        return QueryResult(ids, documents, metadatas, distances)
    
    def get_all_documents(self) -> List[VectorDocument]:
        """
        Get all documents in the vector store.
        
        Returns:
            List of all VectorDocument objects
        """
        return self.documents


# Global vector store instance
_vector_store: SimpleVectorStore = None


def init_vector_store():
    """
    Initialize the global vector store instance.
    
    Should be called once at application startup.
    """
    global _vector_store
    
    try:
        _vector_store = SimpleVectorStore()
        logger.info("Vector store initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize vector store: {str(e)}")
        raise


def query_rules(query: str, n_results: int = 3) -> QueryResult:
    """
    Query the vector store for relevant GSA rules.
    
    Args:
        query: Query string
        n_results: Number of results to return (default: 3)
        
    Returns:
        QueryResult with matching rules
        
    Raises:
        RuntimeError: If vector store not initialized
    """
    if _vector_store is None:
        raise RuntimeError("Vector store not initialized. Call init_vector_store() first.")
    
    return _vector_store.query(query, n_results)


def get_vector_store() -> SimpleVectorStore:
    """
    Get the global vector store instance.
    
    Returns:
        SimpleVectorStore instance
        
    Raises:
        RuntimeError: If vector store not initialized
    """
    if _vector_store is None:
        raise RuntimeError("Vector store not initialized. Call init_vector_store() first.")
    
    return _vector_store
