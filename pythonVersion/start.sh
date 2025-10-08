#!/bin/bash

# Start script for GetGSA Python application
# Activates virtual environment and starts the Flask development server

set -e

echo "🚀 Starting GetGSA Python Application..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first:"
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo "✓ .env file created. Please review and update if needed."
fi

# Run database migrations
echo "🗄️  Running database migrations..."
python manage.py migrate

# Start the application
echo "✓ Starting Flask development server..."
python app.py
