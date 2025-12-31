@echo off
REM Setup script for Personal AI Memory Assistant (Windows)

echo Setting up Personal AI Memory Assistant...

REM Check if .env exists
if not exist backend\.env (
    echo Creating .env file from template...
    copy backend\.env.example backend\.env
    echo Please edit backend\.env and add your OPENAI_API_KEY
)

echo Setup complete!
echo Next steps:
echo 1. Edit backend\.env and add your OPENAI_API_KEY
echo 2. Install backend dependencies: cd backend ^&^& pip install -r requirements.txt
echo 3. Install frontend dependencies: cd frontend ^&^& npm install
echo 4. Start backend: cd backend ^&^& uvicorn app.main:app --reload
echo 5. Start frontend: cd frontend ^&^& npm run dev

pause

