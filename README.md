# RAG Chatbot System

A complete RAG (Retrieval-Augmented Generation) chatbot system with a modern web interface and API backend.

## 🏗️ Architecture

- **Backend**: FastAPI-based Python API with RAG capabilities
- **Frontend**: Next.js with Tailwind CSS and professional UI
- **Database**: SQLite for chat history persistence
- **Vector Store**: FAISS for document embeddings
- **LLM**: Google Gemini 2.5 Pro

## 📁 Project Structure

```
rag-system/
├── rag/                    # Backend API
│   ├── api_server.py      # FastAPI server
│   ├── chains.py          # RAG chains
│   ├── db.py              # Database operations
│   ├── ingest.py          # Document ingestion
│   ├── utils.py           # Utility functions
│   ├── docs/              # Documents to index
│   └── requirements.txt   # Python dependencies
├── ragfront/              # Frontend
│   ├── app/               # Next.js app
│   ├── package.json       # Node.js dependencies
│   └── ...
└── start_rag_system.sh    # Startup script
```

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)
```bash
chmod +x start_rag_system.sh
./start_rag_system.sh
```

### Option 2: Manual Setup

#### Backend Setup
```bash
cd rag
pip install -r requirements.txt
python api_server.py
```

#### Frontend Setup
```bash
cd ragfront
npm install
npm run dev
```

## 🌐 Access Points

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the `rag` directory:

```env
GOOGLE_API_KEY=your_google_api_key_here
MODEL_NAME=gemini-2.5-pro
EMBED_MODEL=text-embedding-004
DOCS_DIR=./docs
CHROMA_DIR=./chroma_db
COLLECTION_NAME=my_collection
```

### Adding Documents
Place your documents (PDF, TXT) in the `rag/docs/` directory. The system will automatically index them on startup.

## 📡 API Endpoints

- `POST /api/chat` - Send a message and get response
- `GET /api/chat/history/{session_id}` - Get chat history
- `POST /api/chat/new-session` - Create new chat session
- `GET /api/health` - Health check

## 🎨 Features

### Frontend
- ✅ Professional OpenAI-like interface
- ✅ Sidebar with chat history (last 3 sessions)
- ✅ Real-time chat with backend
- ✅ Responsive design
- ✅ Error handling and fallbacks

### Backend
- ✅ FastAPI with automatic API docs
- ✅ RAG with document retrieval
- ✅ Chat history persistence
- ✅ Session management
- ✅ CORS enabled for frontend
- ✅ Health checks and monitoring

## 🔍 Troubleshooting

### Backend Issues
1. Check if Google API key is set correctly
2. Ensure documents are in `rag/docs/` directory
3. Check logs for detailed error messages

### Frontend Issues
1. Ensure backend is running on port 8000
2. Check browser console for API errors
3. Verify CORS settings if accessing from different domain

### Common Issues
- **Port conflicts**: Change ports in `api_server.py` and frontend config
- **API key errors**: Verify Google API key has proper permissions
- **Document loading**: Check file formats (PDF, TXT supported)

## 🛠️ Development

### Adding New Features
1. Backend: Modify `api_server.py` and related modules
2. Frontend: Update React components in `ragfront/app/`
3. Test both systems independently

### Extending RAG Capabilities
- Modify `chains.py` for different RAG strategies
- Update `ingest.py` for new document types
- Enhance `db.py` for additional data persistence

## 📝 License

This project is open source and available under the MIT License.
