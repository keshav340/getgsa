#!/bin/bash

# Stop script for GetGSA Python application

set -e

echo "🛑 Stopping GetGSA Python Application..."

# Find and kill Flask processes
PIDS=$(ps aux | grep '[p]ython app.py' | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "ℹ️  No running GetGSA processes found"
    exit 0
fi

echo "Found processes: $PIDS"
kill $PIDS

echo "✓ GetGSA application stopped"
