# GetGSA Python Version - Project Guide

## 📚 Complete Developer Guide

### Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [API Documentation](#api-documentation)
5. [Development Workflow](#development-workflow)
6. [Deployment](#deployment)

---

## Architecture Overview

### Technology Stack

**Backend Framework:** Flask 3.0
- Lightweight WSGI web application framework
- RESTful API design
- Blueprint-based modular routing

**Database:** SQLite → PostgreSQL
- SQLAlchemy ORM for database operations
- Repository pattern for data access
- Migration support via manage.py

**AI/LLM:** Ollama (llama3.2)
- Local LLM inference
- No external API dependencies
- Privacy-preserving (data never leaves your server)

**Document Processing:**
- PyPDF2 for PDF parsing
- python-docx for DOCX parsing
- Native Python for TXT parsing

**Vector Store:** In-memory (upgradable)
- Simple keyword-based matching
- Can be upgraded to ChromaDB, Pinecone, or Weaviate

**Frontend:** Vanilla JavaScript + TailwindCSS
- No build step required
- Progressive enhancement
- Responsive design

### System Flow

```
User Upload → Flask Route → Document Parser → PII Redaction → Database
                                                                   ↓
Client Response ← JSON Formatting ← Compliance Report ← AI Analysis ← Vector Store (RAG)
```

---

## Project Structure

```
pythonVersion/
├── app.py                      # Main Flask application
├── manage.py                   # Database management CLI
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
├── Dockerfile                 # Docker container config
├── docker-compose.yml         # Multi-container setup
│
├── config/
│   ├── __init__.py
│   └── settings.py           # Configuration management
│
├── src/
│   ├── __init__.py
│   │
│   ├── routes/               # API endpoints
│   │   ├── __init__.py
│   │   ├── ingest.py        # POST /api/ingest
│   │   ├── analyze.py       # POST /api/analyze
│   │   └── health.py        # GET /api/healthz
│   │
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── ai_service.py    # LLM integration
│   │   ├── redaction.py     # PII redaction
│   │   ├── vector_store.py  # RAG implementation
│   │   └── document_parser.py # File parsing
│   │
│   ├── db/                  # Data layer
│   │   ├── __init__.py
│   │   ├── database.py      # SQLAlchemy models
│   │   └── repositories.py  # Data access patterns
│   │
│   ├── middleware/          # HTTP middleware
│   │   ├── __init__.py
│   │   └── error_handler.py # Error handling
│   │
│   └── utils/               # Utilities
│       ├── __init__.py
│       └── logger.py        # Logging configuration
│
├── public/                  # Frontend assets
│   ├── index.html
│   ├── app.js
│   └── output.css
│
├── data/                    # SQLite database
│   └── getgsa.db
│
├── logs/                    # Application logs
│   ├── combined.log
│   └── error.log
│
└── tests/                   # Test suite
    ├── __init__.py
    └── test_*.py
```

---

## Core Components

### 1. Application Entry Point (`app.py`)

**Purpose:** Bootstrap the Flask application

**Key Functions:**
- `create_app()`: Application factory
- `initialize_services()`: Setup database and vector store

**Middleware Stack:**
1. Flask-CORS: Cross-origin resource sharing
2. Flask-Talisman: Security headers
3. Flask-Limiter: Rate limiting
4. Custom error handler: Centralized error management

**Example Usage:**
```python
# Development
python app.py

# Production with Gunicorn
gunicorn -w 4 -b 0.0.0.0:3000 app:app
```

### 2. Configuration (`config/settings.py`)

**Purpose:** Centralized configuration management

**Environment Variables:**
- `PORT`: Server port (default: 3000)
- `FLASK_ENV`: development/production
- `DATABASE_PATH`: SQLite database location
- `OLLAMA_BASE_URL`: Ollama API endpoint
- `OLLAMA_MODEL`: LLM model name
- `CONFIDENCE_THRESHOLD`: AI confidence threshold (0-1)

**Auto-initialization:**
- Creates `data/`, `logs/`, `uploads/` directories
- Loads `.env` file if present

### 3. Database Layer (`src/db/`)

**Models:**

**Document**
- Primary table for uploaded documents
- Stores metadata, file info, and redacted content
- Relationships: parsed_fields, redactions

**ParsedField**
- Extracted structured data
- Links to parent document
- Includes confidence scores

**Redaction**
- Audit trail for PII redactions
- Stores type, hash, and position
- For compliance and traceability

**AnalysisResult**
- Stores AI analysis outputs
- Classification, checklist, reports
- Status tracking (pending/processing/completed)

**Repository Pattern:**
```python
# Create
doc = DocumentRepository.create({...})

# Read
doc = DocumentRepository.find_by_id(doc_id)
docs = DocumentRepository.find_by_request_id(request_id)

# Update
DocumentRepository.update(doc_id, {...})
```

### 4. Services Layer

#### Document Parser (`document_parser.py`)

**Supported Formats:**
- PDF: `PyPDF2`
- DOCX: `python-docx`
- TXT: Native Python

**Functions:**
- `parse_document(bytes, mime_type)`: Main parser
- `validate_document_size(size)`: Size validation
- `validate_file_type(mime_type)`: Type validation
- `sanitize_filename(name)`: Security sanitization

#### PII Redaction (`redaction.py`)

**Detection Patterns:**
- Email: RFC 5322 compliant regex
- Phone: Multiple formats (US, international)
- SSN: xxx-xx-xxxx, xxxxxxxxx

**Process:**
1. Scan for PII patterns
2. Generate SHA-256 hashes
3. Replace with `[REDACTED_TYPE]` labels
4. Record positions for audit

**Functions:**
- `redact_pii(text)`: Main redaction
- `contains_pii(text)`: Check for PII
- `verify_redaction(original, redacted)`: Validation

#### Vector Store (`vector_store.py`)

**Implementation:** Simple in-memory keyword matching

**GSA Rules (R1-R5):**
- R1: UEI Requirement (critical)
- R2: NAICS to SIN Mapping (high)
- R3: Contract Value Threshold (critical)
- R4: Labor Category Requirements (high)
- R5: PII Redaction (critical)

**Functions:**
- `init_vector_store()`: Initialize with rules
- `query_rules(query, n)`: Retrieve relevant rules
- `get_vector_store()`: Get instance

**Upgrade Path:**
```python
# Future: Replace with ChromaDB
from chromadb import Client
client = Client()
collection = client.create_collection("gsa_rules")
```

#### AI Service (`ai_service.py`)

**Core Functions:**

**1. Document Classification**
```python
classification = classify_document(text)
# Returns: ClassificationResult
# - document_type: company_profile|past_performance|pricing_sheet|unknown
# - confidence: 0.0-1.0
# - reasoning: explanation
# - should_abstain: bool
```

**2. Field Extraction**
```python
fields = extract_fields(text, doc_type)
# Returns: FieldExtractionResult
# - fields: dict of extracted values
# - confidence: extraction confidence
# - extracted_count: number of fields found
```

**3. Compliance Checking**
```python
checklist = generate_checklist(fields, doc_type, rules)
# Returns: List[ChecklistItem]
# Each item has:
# - requirement: rule description
# - status: compliant|non_compliant|needs_review
# - evidence: supporting text
# - rule_id: GSA rule reference
# - severity: critical|high|medium|low
```

**4. Report Generation**
```python
# Negotiation brief for internal use
brief = generate_negotiation_brief(checklist, fields, doc_type)

# Client-facing email
email = generate_client_email(checklist, company_name)
```

**Ollama Integration:**
- Endpoint: `POST /api/generate`
- Temperature: 0.1 (deterministic)
- Timeout: 60 seconds
- Retry logic: Exponential backoff

### 5. API Routes

#### POST /api/ingest

**Purpose:** Upload and redact documents

**Request:**
```bash
curl -X POST \
  -F "document=@file.pdf" \
  http://localhost:3000/api/ingest
```

**Response:**
```json
{
  "status": "success",
  "message": "Document ingested and redacted successfully",
  "data": {
    "documentId": "uuid",
    "requestId": "uuid",
    "filename": "file.pdf",
    "fileSize": 12345,
    "fileType": "application/pdf",
    "pageCount": 5,
    "redactionCount": 3,
    "redactionsByType": {
      "email": 2,
      "phone": 1,
      "ssn": 0
    },
    "textLength": 5000,
    "processedAt": "2025-01-01T00:00:00"
  }
}
```

#### POST /api/analyze

**Purpose:** Analyze ingested document

**Request:**
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"request_id":"uuid"}' \
  http://localhost:3000/api/analyze
```

**Response:**
```json
{
  "status": "success",
  "message": "Document analyzed successfully",
  "data": {
    "analysisId": "uuid",
    "requestId": "uuid",
    "classification": {
      "documentType": "company_profile",
      "confidence": 0.95,
      "reasoning": "Contains UEI, DUNS, NAICS codes"
    },
    "extractedFields": {
      "fields": {
        "UEI": "ABC123DEF456",
        "company_name": "Tech Corp",
        "NAICS_codes": ["541511", "541512"]
      },
      "confidence": 0.85,
      "count": 3
    },
    "rag": {
      "rulesRetrieved": 5,
      "ruleCitations": ["R1", "R2", "R5"]
    },
    "compliance": {
      "checklist": [...],
      "compliantCount": 4,
      "nonCompliantCount": 1,
      "needsReviewCount": 0
    },
    "outputs": {
      "negotiationBrief": "...",
      "clientEmail": "..."
    }
  }
}
```

#### GET /api/healthz

**Purpose:** System health check

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T00:00:00",
  "services": {
    "database": {
      "status": "healthy",
      "message": "Database connection successful"
    },
    "ai_service": {
      "status": "healthy",
      "message": "Ollama service running"
    },
    "vector_store": {
      "status": "healthy",
      "message": "Vector store initialized with 5 documents"
    }
  }
}
```

---

## Development Workflow

### Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env as needed

# 4. Initialize database
python manage.py migrate

# 5. Start Ollama
ollama serve
ollama pull llama3.2

# 6. Start application
python app.py
```

### Development Commands

```bash
# Run with auto-reload
FLASK_DEBUG=True python app.py

# Run database migrations
python manage.py migrate

# Seed vector store
python manage.py seed

# Run tests
pytest

# Run with coverage
pytest --cov=src

# Code formatting
black src/ tests/

# Linting
flake8 src/ tests/

# Type checking
mypy src/
```

### Adding New Features

**1. Add New Route:**
```python
# src/routes/new_feature.py
from flask import Blueprint

new_bp = Blueprint('new_feature', __name__)

@new_bp.route('', methods=['POST'])
def handle_feature():
    # Implementation
    pass
```

**2. Register Blueprint:**
```python
# app.py
from src.routes import new_bp
app.register_blueprint(new_bp, url_prefix='/api/new')
```

**3. Add Service Logic:**
```python
# src/services/new_service.py
def process_feature(data):
    # Business logic
    pass
```

**4. Add Tests:**
```python
# tests/test_new_feature.py
def test_feature():
    # Test implementation
    pass
```

---

## Deployment

### Production with Gunicorn

```bash
# Install Gunicorn
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:3000 app:app

# With custom config
gunicorn -c gunicorn_config.py app:app
```

### Docker Deployment

```bash
# Build image
docker build -t getgsa-python .

# Run container
docker run -p 3000:3000 getgsa-python

# Or use Docker Compose
docker-compose up -d
```

### Environment Variables

**Production Settings:**
```bash
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your-secure-secret-key
DATABASE_PATH=/path/to/production.db
```

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Monitoring

**Logging:**
- Combined logs: `logs/combined.log`
- Error logs: `logs/error.log`
- Format: JSON structured logging

**Health Checks:**
- Endpoint: `GET /api/healthz`
- Frequency: Every 30 seconds
- Alert on 3 consecutive failures

**Metrics:**
- Request rate
- Response time
- Error rate
- Database connection pool

---

## Migration from Node.js

### Feature Parity Matrix

| Feature | Node.js | Python | Status |
|---------|---------|--------|--------|
| Document Upload | ✅ Express | ✅ Flask | ✅ Complete |
| PDF Parsing | pdf-parse | PyPDF2 | ✅ Complete |
| DOCX Parsing | mammoth | python-docx | ✅ Complete |
| PII Redaction | Regex | Regex | ✅ Complete |
| Database | better-sqlite3 | SQLAlchemy | ✅ Complete |
| AI Integration | axios | requests | ✅ Complete |
| Vector Store | In-memory | In-memory | ✅ Complete |
| Rate Limiting | express-rate-limit | flask-limiter | ✅ Complete |
| Security Headers | helmet | flask-talisman | ✅ Complete |
| Error Handling | Custom | Custom | ✅ Complete |
| Frontend | Same | Same | ✅ Complete |

### API Compatibility

The Python version maintains 100% API compatibility with the Node.js version:
- Same endpoints
- Same request/response formats
- Same error codes
- Same status messages

Clients can switch between versions without code changes.

---

## Troubleshooting

### Common Issues

**1. ImportError: No module named 'flask'**
```bash
# Activate virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

**2. Database locked**
```bash
# Close all connections
rm data/getgsa.db-wal data/getgsa.db-shm
```

**3. Ollama connection refused**
```bash
# Start Ollama service
ollama serve

# Check if running
curl http://localhost:11434/api/tags
```

**4. Port already in use**
```bash
# Find process
lsof -ti:3000

# Kill process
kill $(lsof -ti:3000)
```

---

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## License

MIT License - See LICENSE file for details

---

## Support

- Documentation: README.md
- Issues: GitHub Issues
- Email: support@getgsa.example.com
