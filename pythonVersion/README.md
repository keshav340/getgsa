# GetGSA - Python Version

A production-ready Python application that processes GSA onboarding documents using AI and RAG (Retrieval-Augmented Generation) to extract, validate, and redact sensitive information while maintaining compliance.

## 🚀 Features

- **Intelligent Document Processing**: Automatic classification of company profiles, past performance, and pricing sheets
- **AI-Powered Analysis**: Uses Ollama (llama3.2) for document understanding and field extraction
- **RAG Integration**: Simple in-memory vector store for rule retrieval and compliance checking
- **PII Redaction**: Comprehensive redaction of emails, phone numbers, and SSNs
- **Compliance Validation**: Automated GSA rule compliance checking with citations
- **Report Generation**: Auto-generated negotiation briefs and client emails
- **Modern UI**: Clean, responsive web interface with real-time processing status
- **100% Free Stack**: No paid services required - completely free to deploy and run

## 📋 Prerequisites

- **Python** 3.9+ ([Download](https://www.python.org/downloads/))
- **Ollama** (for AI processing) ([Install](https://ollama.ai/))
- **Git** (for cloning)

## 🛠️ Quick Start

### 1. Clone and Setup Virtual Environment

```bash
# Navigate to the Python version
cd pythonVersion

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install and Configure Ollama

```bash
# Install Ollama (if not already installed)
# macOS/Linux:
curl -L https://ollama.ai/install.sh | sh

# Pull the llama3.2 model
ollama pull llama3.2

# Start Ollama server (if not running)
ollama serve
```

### 3. Configure Environment

```bash
# Copy environment configuration
cp .env.example .env

# Edit .env if needed (defaults should work)
```

### 4. Initialize Database

```bash
# Run database migrations
python manage.py migrate
```

### 5. Start Development Server

```bash
# Start the Flask development server
python app.py

# Or use the provided script
./start.sh
```

The application will be available at `http://localhost:3000`

### 6. Production Deployment

```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:3000 app:app
```

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# The application will be available at http://localhost:3000
```

## 📁 Project Structure

```
pythonVersion/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── manage.py                  # Database management script
├── config/
│   └── settings.py           # Application configuration
├── src/
│   ├── __init__.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── ingest.py         # Document upload endpoint
│   │   ├── analyze.py        # Analysis endpoint
│   │   └── health.py         # Health check endpoint
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_service.py     # LLM integration
│   │   ├── redaction.py      # PII redaction
│   │   ├── vector_store.py   # RAG/Vector store
│   │   └── document_parser.py # Document parsing
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py       # SQLite schema
│   │   └── repositories.py   # Data access layer
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── error_handler.py  # Error handling
│   └── utils/
│       ├── __init__.py
│       └── logger.py         # Logging utility
├── public/
│   ├── index.html           # Frontend UI
│   ├── app.js              # Frontend logic
│   └── output.css          # Tailwind CSS
├── data/
│   └── getgsa.db           # SQLite database
└── logs/
    ├── combined.log
    └── error.log
```

## 📡 API Endpoints

### POST /api/ingest
Upload and redact documents
```bash
curl -X POST -F "document=@file.pdf" http://localhost:3000/api/ingest
```

### POST /api/analyze
Analyze ingested document
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"request_id":"uuid"}' http://localhost:3000/api/analyze
```

### GET /api/healthz
System health check
```bash
curl http://localhost:3000/api/healthz
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_redaction.py
```

## 🔧 Environment Variables

```bash
PORT=3000
FLASK_ENV=development
DATABASE_PATH=./data/getgsa.db
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
CONFIDENCE_THRESHOLD=0.8
RATE_LIMIT_MAX_REQUESTS=100
MAX_FILE_SIZE_MB=10
```

## 🐛 Troubleshooting

### Ollama not running?
```bash
ollama serve
ollama pull llama3.2
```

### Port in use?
```bash
lsof -ti:3000 | xargs kill -9
# Or change PORT in .env
```

### Database issues?
```bash
rm -rf data/getgsa.db
python manage.py migrate
```

### Dependencies broken?
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## 📊 Tech Stack

**Backend**: Python 3.9+, Flask, SQLAlchemy  
**Database**: SQLite → PostgreSQL  
**Vector DB**: In-memory (upgradable to ChromaDB/Pinecone)  
**AI**: Ollama (llama3.2)  
**Frontend**: Vanilla JS, TailwindCSS  
**Testing**: Pytest, Coverage  

## 🔐 Security Features

- [x] PII redaction before AI
- [x] Rate limiting (100 req/hr)
- [x] Security headers (Flask-Talisman)
- [x] Input validation (Marshmallow)
- [x] SQL injection prevention (SQLAlchemy)
- [x] CORS configuration
- [x] Error handling
- [x] Audit logging

## 📈 Key Python Libraries

- **Flask**: Web framework
- **SQLAlchemy**: ORM for database
- **PyPDF2**: PDF parsing
- **python-docx**: DOCX parsing
- **requests**: HTTP client for Ollama
- **Flask-CORS**: CORS handling
- **Flask-Limiter**: Rate limiting
- **Marshmallow**: Data validation
- **pytest**: Testing framework

## 🚦 Migration from Node.js

This Python version maintains 100% feature parity with the Node.js version:

| Feature | Node.js | Python |
|---------|---------|--------|
| Web Framework | Express.js | Flask |
| Database ORM | better-sqlite3 | SQLAlchemy |
| PDF Parsing | pdf-parse | PyPDF2 |
| DOCX Parsing | mammoth | python-docx |
| HTTP Client | axios | requests |
| Validation | joi | marshmallow |
| Testing | jest | pytest |
| Rate Limiting | express-rate-limit | flask-limiter |

## 📚 Documentation

- **README.md** - Getting started
- **ARCHITECTURE.md** - System design
- **API_REFERENCE.md** - API documentation
- **DEPLOYMENT.md** - Deployment guide

---

**Quick Start**: `source venv/bin/activate && pip install -r requirements.txt && python app.py`  
**Quick Test**: Upload sample → Ingest → Analyze  
**100% Free**: No paid services required
