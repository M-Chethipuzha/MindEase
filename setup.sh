#!/bin/bash

# MindEase Setup Script for Unix/Linux/macOS

echo "🧠 MindEase Setup Script"
echo "=========================="

# Check Python version
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Python found: $python_version"
else
    echo "❌ Python 3.9+ required. Please install Python first."
    exit 1
fi

# Check Node.js version
node_version=$(node --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Node.js found: $node_version"
else
    echo "❌ Node.js 16+ required. Please install Node.js first."
    exit 1
fi

echo ""
echo "Setting up Backend..."
echo "====================="

# Backend setup
cd backend

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Copy environment file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit backend/.env file with your configurations"
fi

cd ..

echo ""
echo "Setting up Frontend..."
echo "======================"

# Frontend setup
cd frontend

# Install Node.js dependencies
echo "Installing Node.js dependencies..."
npm install

# Create environment file
if [ ! -f .env ]; then
    echo "Creating frontend .env file..."
    echo "REACT_APP_API_URL=http://localhost:8000" > .env
fi

cd ..

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "To start the application:"
echo ""
echo "1. Start Backend (Terminal 1):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python main.py"
echo ""
echo "2. Start Frontend (Terminal 2):"
echo "   cd frontend" 
echo "   npm start"
echo ""
echo "3. Open your browser:"
echo "   http://localhost:3000"
echo ""
echo "📖 Read README.md for detailed instructions"
echo ""
