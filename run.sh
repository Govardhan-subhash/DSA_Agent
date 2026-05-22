#!/bin/bash

echo "=========================================="
echo "DSA Daily Question Agent"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""

# Initialize database if it doesn't exist
if [ ! -f "data/dsa_agent.db" ]; then
    echo "Initializing database..."
    python init_db.py
    echo ""
fi

# Start the application
echo "Starting DSA Daily Question Agent..."
echo ""
echo "Server will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
python main.py
