#!/bin/bash

# Setup script for GetGSA Python application
# Creates virtual environment and installs dependencies

set -e

echo "🔧 Setting up GetGSA Python Application..."

# Check Python version
PYTHON_VERSION=$(python3.11 --version 2>&1 | awk '{print $2}')
echo "📍 Python version: $PYTHON_VERSION"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3.11 -m venv venv

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data logs uploads

# Run database migrations
echo "🗄️  Initializing database..."
python manage.py migrate

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "  1. Make sure Ollama is running: ollama serve"
echo "  2. Pull the model: ollama pull llama3.2"
echo "  3. Start the app: ./start.sh"
echo ""
echo "Or simply run: python app.py"
