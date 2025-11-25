#!/bin/bash

# Script để chạy Semantic Image Retrieval API

echo "🚀 Starting Semantic Image Retrieval API..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Create vector database directory
echo "📁 Creating vector database directory..."
mkdir -p __vector_db

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cat > .env << EOF
# Model Configuration
MODEL_NAME=google/siglip-base-patch16-224
DEVICE=cpu

# Storage
VECTOR_DB_PATH=__vector_db

# API Configuration
HOST=0.0.0.0
PORT=8000
MAX_IMAGE_SIZE_MB=10
EOF
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Starting API server on http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the API
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

