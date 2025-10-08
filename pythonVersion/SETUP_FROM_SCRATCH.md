# GetGSA Python - Complete Setup from Scratch

This document explains the comprehensive setup script that installs and configures the entire GetGSA Python application from a clean state.

## Overview

The `setupfromscratch.sh` script is designed to take a completely fresh environment and set up the GetGSA Python application with all dependencies, services, and configurations needed to run the application successfully.

## What the Script Does

### 1. System Requirements Check
- ✅ Detects operating system (macOS/Linux)
- ✅ Verifies Python 3.9+ installation
- ✅ Checks for pip, git, and curl availability
- ✅ Validates Python version compatibility

### 2. Environment Preparation
- 🧹 Removes any existing virtual environment
- 🧹 Cleans Python cache files (`*.pyc`, `__pycache__`)
- 🧹 Removes old database files
- 🧹 Clears log files

### 3. Virtual Environment Setup
- 📦 Creates new Python virtual environment using detected Python version
- 📦 Activates the virtual environment
- 📦 Upgrades pip to latest version
- 📦 Installs all dependencies from `requirements.txt`

### 4. Directory Structure
- 📁 Creates required directories: `data/`, `logs/`, `uploads/`
- 📁 Creates ChromaDB directory for future upgrades
- 📁 Adds `.gitkeep` files to preserve empty directories

### 5. Environment Configuration
- ⚙️ Creates comprehensive `.env` file with all settings
- ⚙️ Configures Flask, database, Ollama, and security settings
- ⚙️ Sets up file upload and logging configurations
- ⚙️ Configures AI service parameters

### 6. Database Initialization
- 🗄️ Runs database migrations to create schema
- 🗄️ Seeds vector store with GSA compliance rules
- 🗄️ Verifies database connectivity

### 7. Ollama Installation & Setup
- 🤖 Detects existing Ollama installation
- 🤖 Installs Ollama if not present (via Homebrew or curl)
- 🤖 Starts Ollama service if not running
- 🤖 Downloads `llama3.2` model for AI processing

### 8. System Verification
- ✅ Runs comprehensive verification script
- ✅ Tests all components and connections
- ✅ Validates setup integrity

### 9. Utility Scripts Creation
- 📄 Creates `start.sh` script for easy application startup
- 📄 Creates `stop.sh` script for clean application shutdown
- 📄 Makes all scripts executable

## Usage

### Prerequisites
- macOS or Linux operating system
- Python 3.9, 3.10, or 3.11 installed
- Git installed
- Internet connection for downloading dependencies

### Running the Setup

1. **Navigate to the project directory:**
   ```bash
   cd /path/to/getGSA/pythonVersion
   ```

2. **Run the setup script:**
   ```bash
   ./setupfromscratch.sh
   ```

3. **Follow the on-screen prompts and wait for completion**

The script will guide you through each step and provide detailed feedback about what it's doing.

### Expected Output

The script provides colorful, detailed output showing:
- ✅ Green checkmarks for successful operations
- ⚠️ Yellow warnings for non-critical issues
- ❌ Red errors for problems that need attention
- ℹ️ Blue information messages for status updates

## What Gets Installed

### Python Dependencies
```
Flask==3.0.0              # Web framework
Flask-CORS==4.0.0          # Cross-origin resource sharing
Flask-Limiter==3.5.0       # Rate limiting
Flask-Talisman==1.1.0      # Security headers
SQLAlchemy==2.0.30         # Database ORM
PyPDF2==3.0.1              # PDF processing
python-docx==1.1.0         # Word document processing
python-magic==0.4.27       # File type detection
requests==2.31.0           # HTTP client
marshmallow==3.20.1        # Data validation
python-dotenv==1.0.0       # Environment variables
python-dateutil==2.8.2     # Date utilities
colorlog==6.8.0            # Colored logging
Werkzeug==3.0.1           # WSGI utilities
pytest==7.4.3             # Testing framework
pytest-cov==4.1.0         # Test coverage
pytest-flask==1.3.0        # Flask testing
gunicorn==21.2.0           # Production server
black==23.12.1             # Code formatter
flake8==6.1.0              # Code linter
mypy==1.7.1                # Type checker
```

### External Services
- **Ollama**: Local AI inference engine
- **llama3.2**: Language model for document analysis

### Configuration Files Created
- `.env`: Environment configuration
- `start.sh`: Application startup script
- `stop.sh`: Application shutdown script

## Directory Structure After Setup

```
pythonVersion/
├── .env                    # Environment configuration
├── setupfromscratch.sh     # This setup script
├── start.sh               # Startup script
├── stop.sh                # Shutdown script
├── app.py                 # Main application
├── manage.py              # Database management
├── requirements.txt       # Python dependencies
├── venv/                  # Virtual environment
│   ├── bin/
│   ├── lib/
│   └── ...
├── data/                  # Database and data files
│   ├── getgsa.db         # SQLite database
│   └── chroma/           # Future vector store
├── logs/                  # Application logs
│   ├── combined.log      # All logs
│   └── error.log         # Error logs
├── uploads/               # File upload directory
├── src/                   # Source code
│   ├── routes/           # API endpoints
│   ├── services/         # Business logic
│   ├── db/               # Database models
│   ├── middleware/       # Request middleware
│   └── utils/            # Utilities
└── config/                # Configuration modules
```

## Starting the Application

After setup completes, you can start the application using:

```bash
# Quick start
./start.sh

# Or manual start
source venv/bin/activate
python app.py
```

The application will be available at:
- **Web Interface**: http://localhost:3000
- **API Health Check**: http://localhost:3000/api/healthz

## Troubleshooting

### Common Issues

1. **Python Version Error**
   - Ensure Python 3.9+ is installed
   - Install via Homebrew: `brew install python@3.11`

2. **Ollama Installation Fails**
   - Check internet connection
   - Install manually: `curl -fsSL https://ollama.ai/install.sh | sh`

3. **Permission Denied**
   - Make script executable: `chmod +x setupfromscratch.sh`

4. **Port 3000 Already in Use**
   - Stop other services using port 3000
   - Or modify PORT in `.env` file

### Verification

Run the verification script to check all components:
```bash
source venv/bin/activate
python verify.py
```

### Logs

Check logs for issues:
```bash
# Application logs
tail -f logs/combined.log

# Error logs only
tail -f logs/error.log
```

## Features Included

### Document Processing
- ✅ PDF parsing with metadata extraction
- ✅ Word document processing
- ✅ Text file processing
- ✅ PII redaction (emails, phones, SSNs)
- ✅ File validation and security

### AI Analysis
- ✅ Document classification
- ✅ Field extraction
- ✅ Compliance checking against GSA rules
- ✅ Report generation
- ✅ Negotiation brief creation
- ✅ Client email generation

### Database & Storage
- ✅ SQLite database with full schema
- ✅ Document metadata storage
- ✅ Redaction audit trail
- ✅ Analysis results storage
- ✅ Vector store for compliance rules

### Web Interface
- ✅ Modern responsive UI
- ✅ Drag & drop file upload
- ✅ Real-time processing feedback
- ✅ Results visualization
- ✅ Download capabilities

### API Endpoints
- ✅ RESTful API design
- ✅ Health check endpoint
- ✅ Document ingestion endpoint
- ✅ Analysis endpoint
- ✅ Error handling and validation

### Security Features
- ✅ CORS protection
- ✅ Rate limiting
- ✅ Security headers
- ✅ File type validation
- ✅ Input sanitization

### Production Ready
- ✅ Docker support
- ✅ Gunicorn WSGI server
- ✅ Comprehensive logging
- ✅ Error monitoring
- ✅ Health checks

## Next Steps

After running the setup script:

1. **Test the Application**
   - Upload a sample document
   - Verify ingestion and analysis work
   - Check logs for any errors

2. **Customize Configuration**
   - Review `.env` file settings
   - Adjust rate limits or file size limits
   - Configure production settings

3. **Production Deployment**
   - Use Docker: `docker-compose up -d`
   - Configure reverse proxy
   - Set up SSL certificates
   - Use PostgreSQL for production database

4. **Development**
   - Read `PROJECT_GUIDE.md` for architecture
   - See `TESTING.md` for testing guidelines
   - Check `README.md` for API documentation

## Support

If you encounter issues:
1. Check the logs: `tail -f logs/combined.log`
2. Run verification: `python verify.py`
3. Review this documentation
4. Check the project documentation in the `docs/` folder

The setup script is designed to be idempotent - you can run it multiple times safely if needed.