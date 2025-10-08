#!/bin/bash

# GetGSA Python - Complete Setup from Scratch
# This script sets up the entire Python GetGSA application from a clean state
# Prerequisites: Python 3.11+, Git, and macOS/Linux

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

log_header() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to get Python version
get_python_version() {
    if command_exists python3.11; then
        echo "python3.11"
    elif command_exists python3.10; then
        echo "python3.10"
    elif command_exists python3.9; then
        echo "python3.9"
    elif command_exists python3; then
        local version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
        if [[ "$version" == "3.11" || "$version" == "3.10" || "$version" == "3.9" ]]; then
            echo "python3"
        else
            echo ""
        fi
    else
        echo ""
    fi
}

# Start setup
clear
echo -e "${GREEN}"
cat << "EOF"
╔══════════════════════════════════════════════════════════════════════════════╗
║                     GetGSA Python - Complete Setup                          ║
║                           From Scratch Installation                          ║
╚══════════════════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

log_info "This script will set up GetGSA Python application from scratch"
log_info "Estimated setup time: 5-10 minutes"
echo ""

# Step 1: System Requirements Check
log_header "1. System Requirements Check"

# Check operating system
if [[ "$OSTYPE" == "darwin"* ]]; then
    log_success "macOS detected"
    OS="macos"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    log_success "Linux detected"
    OS="linux"
else
    log_error "Unsupported operating system: $OSTYPE"
    log_info "This script supports macOS and Linux only"
    exit 1
fi

# Check Python version
log_info "Checking Python installation..."
PYTHON_CMD=$(get_python_version)
if [[ -z "$PYTHON_CMD" ]]; then
    log_error "Python 3.9+ is required but not found"
    log_info "Please install Python 3.9, 3.10, or 3.11:"
    if [[ "$OS" == "macos" ]]; then
        echo "  brew install python@3.11"
    else
        echo "  sudo apt-get update && sudo apt-get install python3.11 python3.11-venv python3.11-dev"
    fi
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
log_success "Python $PYTHON_VERSION found ($PYTHON_CMD)"

# Check pip
if ! $PYTHON_CMD -m pip --version >/dev/null 2>&1; then
    log_error "pip is required but not found"
    log_info "Please install pip for your Python version"
    exit 1
fi
log_success "pip is available"

# Check git
if ! command_exists git; then
    log_error "Git is required but not found"
    log_info "Please install Git:"
    if [[ "$OS" == "macos" ]]; then
        echo "  brew install git"
    else
        echo "  sudo apt-get install git"
    fi
    exit 1
fi
log_success "Git is available"

# Check curl
if ! command_exists curl; then
    log_error "curl is required but not found"
    exit 1
fi
log_success "curl is available"

# Step 2: Project Directory Setup
log_header "2. Project Directory Setup"

PROJECT_DIR="$(pwd)"
log_info "Current directory: $PROJECT_DIR"

# Verify we're in the right directory
if [[ ! -f "app.py" || ! -f "requirements.txt" ]]; then
    log_error "This doesn't appear to be the GetGSA Python project directory"
    log_info "Please run this script from the pythonVersion directory"
    exit 1
fi
log_success "Project directory verified"

# Step 3: Clean Previous Installation
log_header "3. Clean Previous Installation"

log_info "Removing old virtual environment..."
if [[ -d "venv" ]]; then
    rm -rf venv
    log_success "Old virtual environment removed"
else
    log_info "No previous virtual environment found"
fi

log_info "Cleaning Python cache files..."
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
log_success "Python cache cleaned"

log_info "Cleaning old database..."
if [[ -f "data/getgsa.db" ]]; then
    rm -f data/getgsa.db
    log_success "Old database removed"
fi

log_info "Cleaning log files..."
if [[ -f "logs/combined.log" ]]; then
    > logs/combined.log
fi
if [[ -f "logs/error.log" ]]; then
    > logs/error.log
fi
log_success "Log files cleaned"

# Step 4: Virtual Environment Setup
log_header "4. Virtual Environment Setup"

log_info "Creating Python virtual environment..."
$PYTHON_CMD -m venv venv
log_success "Virtual environment created"

log_info "Activating virtual environment..."
source venv/bin/activate
log_success "Virtual environment activated"

log_info "Upgrading pip..."
python -m pip install --upgrade pip --quiet
pip_version=$(pip --version | cut -d' ' -f2)
log_success "pip upgraded to version $pip_version"

# Step 5: Dependencies Installation
log_header "5. Dependencies Installation"

log_info "Installing Python dependencies from requirements.txt..."
log_info "This may take a few minutes..."

# Install with progress
pip install -r requirements.txt --progress-bar off

log_success "All Python dependencies installed successfully"

# Verify key packages
log_info "Verifying key package installations..."
python -c "import flask; print(f'Flask {flask.__version__}')" && log_success "Flask verified"
python -c "import sqlalchemy; print(f'SQLAlchemy {sqlalchemy.__version__}')" && log_success "SQLAlchemy verified"
python -c "import requests; print(f'Requests {requests.__version__}')" && log_success "Requests verified"

# Step 6: Directory Structure Creation
log_header "6. Directory Structure Creation"

log_info "Creating required directories..."
mkdir -p data logs uploads
mkdir -p data/chroma  # For future ChromaDB upgrade

# Create .gitkeep files
touch data/.gitkeep logs/.gitkeep uploads/.gitkeep

log_success "Directory structure created"

# Step 7: Environment Configuration
log_header "7. Environment Configuration"

log_info "Setting up environment configuration..."

# Create .env file if it doesn't exist
if [[ ! -f ".env" ]]; then
    log_info "Creating .env file..."
    cat > .env << 'EOF'
# GetGSA Python Environment Configuration

# Application Settings
FLASK_ENV=development
FLASK_DEBUG=true
PORT=3000
HOST=0.0.0.0

# Database Configuration
DATABASE_URL=sqlite:///./data/getgsa.db

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Security Settings
SECRET_KEY=dev-secret-key-change-in-production

# File Upload Settings
MAX_FILE_SIZE=10485760  # 10MB in bytes
ALLOWED_EXTENSIONS=pdf,docx,txt

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/combined.log
ERROR_LOG_FILE=logs/error.log

# AI Service Settings
AI_CONFIDENCE_THRESHOLD=0.7
AI_MAX_TOKENS=2048
AI_TEMPERATURE=0.1

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
EOF
    log_success ".env file created"
else
    log_info ".env file already exists, skipping creation"
fi

# Step 8: Database Initialization
log_header "8. Database Initialization"

log_info "Initializing database schema..."
python manage.py migrate
log_success "Database schema initialized"

log_info "Seeding vector store with GSA compliance rules..."
python manage.py seed
log_success "Vector store seeded"

# Step 9: Ollama Installation and Setup
log_header "9. Ollama Installation and Setup"

log_info "Checking for Ollama installation..."
if command_exists ollama; then
    log_success "Ollama is already installed"
    OLLAMA_VERSION=$(ollama --version 2>/dev/null | head -1 || echo "unknown")
    log_info "Ollama version: $OLLAMA_VERSION"
else
    log_warning "Ollama not found. Installing Ollama..."
    
    if [[ "$OS" == "macos" ]]; then
        if command_exists brew; then
            brew install ollama
        else
            log_info "Installing Ollama via curl..."
            curl -fsSL https://ollama.ai/install.sh | sh
        fi
    else
        log_info "Installing Ollama via curl..."
        curl -fsSL https://ollama.ai/install.sh | sh
    fi
    
    log_success "Ollama installed"
fi

# Check if Ollama service is running
log_info "Checking Ollama service status..."
if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    log_success "Ollama service is running"
else
    log_warning "Ollama service is not running"
    log_info "Starting Ollama service..."
    
    # Start Ollama in background
    if [[ "$OS" == "macos" ]]; then
        # On macOS, try using launchctl or just run in background
        nohup ollama serve >/dev/null 2>&1 &
    else
        # On Linux, try systemctl or run in background
        if command_exists systemctl; then
            sudo systemctl start ollama 2>/dev/null || nohup ollama serve >/dev/null 2>&1 &
        else
            nohup ollama serve >/dev/null 2>&1 &
        fi
    fi
    
    # Wait for service to start
    log_info "Waiting for Ollama service to start..."
    for i in {1..30}; do
        if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
            log_success "Ollama service started"
            break
        fi
        if [[ $i -eq 30 ]]; then
            log_warning "Ollama service may not have started properly"
            log_info "You may need to start it manually: ollama serve"
        fi
        sleep 1
    done
fi

# Pull required model
log_info "Checking for llama3.2 model..."
if ollama list | grep -q "llama3.2"; then
    log_success "llama3.2 model is already available"
else
    log_info "Pulling llama3.2 model (this may take several minutes)..."
    ollama pull llama3.2
    log_success "llama3.2 model downloaded"
fi

# Step 10: System Verification
log_header "10. System Verification"

log_info "Running system verification..."
python verify.py

# Step 11: Final Setup
log_header "11. Final Setup and Testing"

log_info "Creating startup scripts..."

# Create start.sh if it doesn't exist or update it
cat > start.sh << 'EOF'
#!/bin/bash

# GetGSA Python - Start Script

set -e

echo "🚀 Starting GetGSA Python Application..."

# Check if virtual environment exists
if [[ ! -d "venv" ]]; then
    echo "❌ Virtual environment not found. Please run setupfromscratch.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo "⚠️  Ollama service is not running. Starting it..."
    nohup ollama serve >/dev/null 2>&1 &
    echo "⏳ Waiting for Ollama to start..."
    sleep 5
fi

# Start the application
echo "🌟 Starting GetGSA server on http://localhost:3000"
python app.py
EOF

chmod +x start.sh
log_success "start.sh script created"

# Create stop.sh
cat > stop.sh << 'EOF'
#!/bin/bash

# GetGSA Python - Stop Script

echo "🛑 Stopping GetGSA Python Application..."

# Kill Flask processes
pkill -f "python.*app.py" 2>/dev/null || true

# Optionally stop Ollama (uncomment if you want to stop Ollama too)
# pkill -f "ollama serve" 2>/dev/null || true

echo "✅ GetGSA application stopped"
EOF

chmod +x stop.sh
log_success "stop.sh script created"

# Step 12: Success Summary
log_header "12. Setup Complete!"

log_success "GetGSA Python application has been successfully set up from scratch!"
echo ""

echo -e "${GREEN}📋 Setup Summary:${NC}"
echo -e "  • Python version: $PYTHON_VERSION"
echo -e "  • Virtual environment: ✅ Created and activated"
echo -e "  • Dependencies: ✅ All installed"
echo -e "  • Database: ✅ Initialized with schema"
echo -e "  • Vector store: ✅ Seeded with GSA rules"
echo -e "  • Ollama: ✅ Installed and configured"
echo -e "  • Model: ✅ llama3.2 downloaded"
echo -e "  • Configuration: ✅ .env file ready"
echo ""

echo -e "${BLUE}🚀 Quick Start Commands:${NC}"
echo -e "  ${GREEN}Start application:${NC}  ./start.sh"
echo -e "  ${GREEN}Stop application:${NC}   ./stop.sh"
echo -e "  ${GREEN}Manual start:${NC}       source venv/bin/activate && python app.py"
echo -e "  ${GREEN}Run tests:${NC}          source venv/bin/activate && python -m pytest"
echo -e "  ${GREEN}View logs:${NC}          tail -f logs/combined.log"
echo ""

echo -e "${BLUE}🌐 Access Points:${NC}"
echo -e "  ${GREEN}Web Interface:${NC}  http://localhost:3000"
echo -e "  ${GREEN}API Health:${NC}     http://localhost:3000/api/healthz"
echo -e "  ${GREEN}API Docs:${NC}       See README.md for endpoint documentation"
echo ""

echo -e "${BLUE}📚 Next Steps:${NC}"
echo -e "  1. Review and customize .env file if needed"
echo -e "  2. Start the application: ./start.sh"
echo -e "  3. Open http://localhost:3000 in your browser"
echo -e "  4. Upload a test document to verify everything works"
echo -e "  5. Check logs/combined.log for any issues"
echo ""

echo -e "${YELLOW}💡 Tips:${NC}"
echo -e "  • Keep this terminal open to see application logs"
echo -e "  • Use Ctrl+C to stop the development server"
echo -e "  • For production deployment, see docker-compose.yml"
echo -e "  • Read PROJECT_GUIDE.md for detailed documentation"
echo ""

echo -e "${GREEN}🎉 Happy coding with GetGSA Python!${NC}"
echo ""

# Deactivate virtual environment for clean exit
deactivate 2>/dev/null || true

log_success "Setup from scratch completed successfully! 🎊"