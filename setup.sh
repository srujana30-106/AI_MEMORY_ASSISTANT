#!/bin/bash

# Setup script for Personal AI Memory Assistant

echo "Setting up Personal AI Memory Assistant..."

# Check if .env exists
if [ ! -f backend/.env ]; then
    echo "Creating .env file from template..."
    cp backend/.env.example backend/.env
    echo "Please edit backend/.env and add your OPENAI_API_KEY"
fi

# Check if PostgreSQL is running
echo "Checking PostgreSQL..."
if ! command -v psql &> /dev/null; then
    echo "PostgreSQL is not installed. Please install PostgreSQL with pgvector extension."
    exit 1
fi

# Check if database exists
echo "Setting up database..."
psql -U postgres -c "CREATE DATABASE memory_assistant;" 2>/dev/null || echo "Database may already exist"

# Enable pgvector extension
echo "Enabling pgvector extension..."
psql -U postgres -d memory_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;" || echo "Extension may already exist"

echo "Setup complete!"
echo "Next steps:"
echo "1. Edit backend/.env and add your OPENAI_API_KEY"
echo "2. Install backend dependencies: cd backend && pip install -r requirements.txt"
echo "3. Install frontend dependencies: cd frontend && npm install"
echo "4. Start backend: cd backend && uvicorn app.main:app --reload"
echo "5. Start frontend: cd frontend && npm run dev"

