#!/bin/bash

# Start Development Servers for Todo App
# Usage: ./start-dev.sh

echo "==================================="
echo "Starting Todo App Development Servers"
echo "==================================="

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    echo "Error: Run this script from the project root directory"
    exit 1
fi

# Option 1: Try Docker Compose first
if command -v docker &> /dev/null && docker info &> /dev/null; then
    echo "Docker detected. Starting with Docker Compose..."
    docker compose up --build
else
    echo "Docker not available. Starting manually..."

    # Start backend in background
    echo "Starting backend..."
    cd backend

    # Create venv if needed
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi

    source venv/bin/activate
    pip install -r requirements.txt -q

    # Create .env if missing
    if [ ! -f ".env" ]; then
        echo "DATABASE_URL=sqlite:///./todos.db" > .env
        echo "JWT_SECRET=dev-secret-key-$(openssl rand -hex 16)" >> .env
        echo "FRONTEND_URL=http://localhost:3000" >> .env
        echo "DEBUG=true" >> .env
    fi

    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!
    cd ..

    # Start frontend
    echo "Starting frontend..."
    cd frontend

    # Create .env.local if missing
    if [ ! -f ".env.local" ]; then
        echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
    fi

    npm install -q
    npm run dev &
    FRONTEND_PID=$!
    cd ..

    echo ""
    echo "==================================="
    echo "Services started!"
    echo "Frontend: http://localhost:3000"
    echo "Backend:  http://localhost:8000"
    echo "API Docs: http://localhost:8000/docs"
    echo "==================================="
    echo "Press Ctrl+C to stop all services"

    # Wait and cleanup on exit
    trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
    wait
fi
