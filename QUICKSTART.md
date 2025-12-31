# 🚀 Quick Start Guide

## Prerequisites Checklist

Before running, make sure you have:
- ✅ Python 3.11+ installed
- ✅ Node.js 18+ installed
- ✅ PostgreSQL 14+ with pgvector extension installed
- ✅ OpenAI API key (get from https://platform.openai.com/api-keys)

---

## Method 1: Quick Setup (Recommended for First Time)

### Step 1: Set Up Environment Variables

```bash
# Windows
copy backend\.env.example backend\.env

# Linux/Mac
cp backend/.env.example backend/.env
```

### Step 2: Add Your OpenAI API Key

Open `backend/.env` in a text editor and replace:
```
OPENAI_API_KEY=your_openai_api_key_here
```
with your actual API key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### Step 3: Set Up Database

**Option A: Using Docker (Easiest)**
```bash
# Start only PostgreSQL with pgvector
docker run -d \
  --name memory_assistant_db \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=memory_assistant \
  -p 5432:5432 \
  pgvector/pgvector:pg16
```

**Option B: Local PostgreSQL**
```bash
# Create database
createdb memory_assistant

# Enable pgvector extension
psql memory_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### Step 4: Install Backend Dependencies

```bash
cd backend

# Create virtual environment (if not exists)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Start Backend Server

```bash
# Make sure you're in backend directory with venv activated
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Step 6: Install Frontend Dependencies (New Terminal)

Open a **new terminal window** and:

```bash
cd frontend

# Install dependencies
npm install
```

### Step 7: Start Frontend Server

```bash
# Still in frontend directory
npm run dev
```

You should see:
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:3000/
```

### Step 8: Access the Application

- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## Method 2: Using Docker Compose (All-in-One)

### Step 1: Set Up Environment

```bash
# Windows
copy backend\.env.example backend\.env

# Linux/Mac
cp backend/.env.example backend/.env
```

### Step 2: Add OpenAI API Key

Edit `backend/.env` and add your API key.

### Step 3: Start Everything

```bash
docker-compose up -d
```

This will start:
- PostgreSQL with pgvector
- Backend API server
- Frontend development server

### Step 4: Access the Application

- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Stop Services

```bash
docker-compose down
```

---

## Troubleshooting

### Backend Issues

**Error: Module not found**
```bash
# Make sure venv is activated and dependencies are installed
cd backend
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

**Error: Database connection failed**
- Check if PostgreSQL is running
- Verify DATABASE_URL in `.env` file
- Make sure pgvector extension is enabled

**Error: OpenAI API key invalid**
- Check your API key in `backend/.env`
- Make sure there are no extra spaces
- Verify the key is active at https://platform.openai.com/api-keys

### Frontend Issues

**Error: Cannot connect to backend**
- Make sure backend is running on port 8000
- Check `vite.config.js` proxy settings
- Verify CORS settings in `backend/app/config.py`

**Error: npm install fails**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Database Issues

**pgvector extension not found**
```bash
# Install pgvector extension
# For Docker:
docker exec -it memory_assistant_db psql -U postgres -d memory_assistant -c "CREATE EXTENSION vector;"

# For local PostgreSQL:
psql memory_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

---

## Running in Production

### Backend (Production Mode)

```bash
cd backend
venv\Scripts\activate  # Windows
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend (Production Build)

```bash
cd frontend
npm run build
npm run preview
```

---

## Quick Commands Reference

### Backend
```bash
# Activate venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run server
uvicorn app.main:app --reload

# Run with specific host/port
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
# Install dependencies
npm install

# Development server
npm run dev

# Production build
npm run build

# Preview production build
npm run preview
```

### Database
```bash
# Connect to database
psql -U postgres -d memory_assistant

# Check pgvector extension
\dx vector

# View tables
\dt
```

---

## Next Steps

1. ✅ Backend and Frontend are running
2. 📝 Create your first note in the Notes module
3. ✅ Add your first task in the Todos module
4. 🎤 Try voice interaction in the Voice module
5. 🔍 Test semantic search by searching for notes
6. ❓ Ask questions about your notes using "Want to know more"

Enjoy your Personal AI Memory Assistant! 🎉





