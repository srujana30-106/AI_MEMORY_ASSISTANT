# Personal AI Memory Assistant

A comprehensive personal AI assistant with two independent modules: **Personal Key Notes Memory Assistant** and **Daily To-Do & Forgetfulness Assistant**. Built with modern tech stack including RAG pipeline, relevance gating, agent-based modular design, function calling, and voice-first interaction.

## 🚀 Features

### Module 1: Personal Key Notes Memory Assistant
- **Semantic Search**: Find notes using meaning similarity, not exact keywords
- **RAG Pipeline**: Explicit retrieval-augmented generation for answering questions
- **Relevance Gating**: Ensures answers are only provided for relevant questions
- **Date Filtering**: Filter notes by day, date, month, and year
- **"Want to know more"**: Deep dive into specific notes with contextual Q&A

### Module 2: Daily To-Do & Forgetfulness Assistant
- **Task Management**: Add, complete, and delete daily tasks
- **Forgetfulness Detection**: Identify incomplete tasks when asked
- **Natural Language Queries**: Ask about tasks in conversational manner
- **Date-based Organization**: View tasks by specific dates

### Voice Interaction (FREE - Browser Based)
- **Speech-to-Text**: Using Web Speech API (SpeechRecognition) - No API keys required!
- **Text-to-Speech**: Using Browser speechSynthesis API - Completely free!
- **Live Transcription**: See your speech transcribed in real-time
- **Auto Playback**: Responses are automatically read aloud
- **Complete Voice Pipeline**: STT → Process → TTS in one flow
- **Module Selection**: Choose between Memory or Todo modules for voice queries
- **Browser Support**: Works in Chrome, Edge, and Safari (requires HTTPS or localhost)

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with pgvector extension
- **Vector DB**: pgvector for semantic search
- **Embeddings**: OpenAI text-embedding-3-small
- **LLM**: OpenAI GPT-4o-mini
- **Voice STT**: Web Speech API (Browser-based, FREE)
- **Voice TTS**: Browser speechSynthesis API (FREE)

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **HTTP Client**: Axios

### Architecture
- **RAG Pipeline**: Explicit retrieval → relevance gating → generation
- **Agent-based Design**: Modular agents (MemoryAgent, TodoAgent) with function calling
- **REST APIs**: Clean RESTful endpoints
- **Voice-first**: Designed for voice interaction with fallback to text

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+ with pgvector extension
- Docker and Docker Compose (optional, for containerized setup)
- OpenAI API key

## 🔧 Installation

### Option 1: Docker Compose (Recommended)

1. Clone the repository:
```bash
cd MEMEORY_ASSISTANT
```

2. Create a `.env` file in the backend directory:
```bash
# On Linux/Mac:
cp backend/.env.example backend/.env

# On Windows:
copy backend\.env.example backend\.env
```

3. Edit `backend/.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_actual_openai_api_key_here
```
**Important**: Replace `your_actual_openai_api_key_here` with your real OpenAI API key from https://platform.openai.com/api-keys

4. Start all services:
```bash
docker-compose up -d
```

5. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Manual Setup

#### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up PostgreSQL database:
```bash
# Create database
createdb memory_assistant

# Enable pgvector extension
psql memory_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

5. Create `.env` file:
```bash
# On Linux/Mac:
cp .env.example .env

# On Windows:
copy .env.example .env
```
Then edit `.env` and add your OpenAI API key (replace `your_openai_api_key_here` with your actual key).

6. Run the backend:
```bash
uvicorn app.main:app --reload
```

#### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the frontend:
```bash
npm run dev
```

## 📖 Usage

### Module 1: Key Notes Memory

1. **Save a Note**: Click "Add Note" and enter your note content. Optionally add date filters.

2. **Search Notes**: Enter any word, phrase, or question in the search box. The system uses semantic search to find relevant notes.

3. **Ask Questions**: Click "Want to know more" on any note, then ask questions. The system will:
   - Check relevance using relevance gating
   - Answer only if the question is relevant to the note
   - Provide detailed answers based on the note content

4. **Filter Notes**: Use the filter options to search by day, date, month, or year.

### Module 2: Daily To-Do

1. **Add Tasks**: Click "Add Task" and enter your task description.

2. **Check Pending Tasks**: Ask questions like:
   - "Did I forget to complete any task today?"
   - "Do I have any pending tasks?"
   - "What tasks are incomplete?"

3. **Complete Tasks**: Check the checkbox next to any task to mark it as complete.

4. **View by Date**: Select a date to view tasks for that specific day.

### Voice Interaction

1. **Select Module**: Choose "Memory" or "Todo" module.

2. **Start Recording**: Click the microphone button to start recording.

3. **Stop Recording**: Click again to stop and process your query.

4. **Listen to Response**: The system will automatically play the audio response, or click "Play Audio" to replay.

## 🔌 API Endpoints

### Notes API
- `POST /api/notes/` - Create a note
- `GET /api/notes/` - Get all notes
- `GET /api/notes/{id}` - Get a specific note
- `POST /api/notes/search` - Semantic search
- `POST /api/notes/query` - Natural language query
- `POST /api/notes/{id}/ask` - Ask question about a note
- `DELETE /api/notes/{id}` - Delete a note

### Todos API
- `POST /api/todos/` - Create a todo
- `GET /api/todos/` - Get todos for a date
- `GET /api/todos/pending` - Get pending todos
- `GET /api/todos/{id}` - Get a specific todo
- `PUT /api/todos/{id}` - Update a todo
- `POST /api/todos/query` - Natural language query
- `DELETE /api/todos/{id}` - Delete a todo

### Voice Interaction
- **Client-Side Only**: Voice processing happens entirely in the browser using Web Speech API
- **No Backend Voice APIs**: Voice is converted to text in the browser, then sent as regular text queries
- **Speech-to-Text**: Browser's SpeechRecognition API (free, no API keys)
- **Text-to-Speech**: Browser's speechSynthesis API (free, no API keys)
- **Note**: Backend voice endpoints exist but are optional (for future use with paid services if needed)

## 🏗️ Architecture

### RAG Pipeline
1. **Retrieval**: Semantic search using pgvector cosine similarity
2. **Relevance Gating**: LLM-based relevance check before answering
3. **Generation**: Context-aware answer generation using retrieved notes

### Agent Design
- **MemoryAgent**: Handles note operations with function calling
- **TodoAgent**: Handles task operations with function calling
- Both agents use OpenAI function calling for modular, tool-based interactions

### Database Schema
- **notes**: Stores notes with vector embeddings (1536 dimensions)
- **todos**: Stores tasks with completion status and dates

## 🔐 Environment Variables

See `backend/.env.example` for all available configuration options.

Key variables:
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `DATABASE_URL`: PostgreSQL connection string
- `SIMILARITY_THRESHOLD`: Minimum similarity score for retrieval (default: 0.7)
- `ENABLE_FUNCTION_CALLING`: Enable/disable agent function calling

## 🧪 Testing

### Backend
```bash
cd backend
pytest  # If tests are added
```

### Frontend
```bash
cd frontend
npm test  # If tests are added
```

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please open an issue on the repository.

---

**Built with ❤️ using modern AI technologies**

