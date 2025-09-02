#!/bin/bash

# RAG System Startup Script
# This script starts both the backend API and frontend

echo "🚀 Starting RAG System..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js first."
    exit 1
fi

# Function to cleanup background processes
cleanup() {
    echo "🛑 Shutting down..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

echo "📦 Installing backend dependencies..."
cd rag
pip install -r requirements.txt

echo "🔧 Starting backend API server..."
python api_server.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

echo "📦 Installing frontend dependencies..."
cd ../ragfront
npm install

echo "🎨 Starting frontend development server..."
npm run dev &
FRONTEND_PID=$!

echo "✅ RAG System is running!"
echo "🌐 Frontend: http://localhost:3000"
echo "🔌 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for both processes
wait
