# Instacart MBA AI Chatbot

An intelligent conversational AI system for exploring Instacart's Market Basket Analysis dataset using natural language queries. The system combines SQL queries, semantic search, and AI-powered analysis to provide comprehensive insights.

## 🎯 Features

- **Natural Language Interface**: Ask questions in plain English
- **Multi-Modal Retrieval**: Combines SQL queries with semantic vector search
- **Intent-Based Routing**: Automatically selects the right tools for your query
- **Conversational Memory**: Maintains context across conversation turns
- **Semantic Product Search**: Find products by meaning, not just keywords
- **Real-Time Analytics**: Statistical analysis and pattern detection
- **Modern UI**: Clean, responsive React frontend

## 🏗️ Architecture

- **Backend**: FastAPI (Python) with agentic RAG orchestration
- **Frontend**: React + TypeScript + Tailwind CSS
- **Database**: PostgreSQL with pgvector extension
- **AI Model**: OpenAI GPT-4 for conversation
- **Embeddings**: SentenceTransformers (all-MiniLM-L6-v2) for semantic search

## 📋 Prerequisites

### Required Software

1. **Python 3.9+**
   ```bash
   python --version  # Should be 3.9 or higher
   ```

2. **Node.js 18+**
   ```bash
   node --version  # Should be 18 or higher
   ```

3. **PostgreSQL 12+** with **pgvector extension**
   - For macOS: `brew install postgresql@16`
   - For Linux: `sudo apt-get install postgresql postgresql-contrib`
   - pgvector: See installation guide below

4. **Git**
   ```bash
   git --version
   ```

### API Keys

- **OpenAI API Key**: Required for LLM functionality
  - Get one at: https://platform.openai.com/api-keys

## 🚀 Quick Start

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd InstacartMBA-AI
```

### Step 2: Set Up PostgreSQL

#### Install PostgreSQL

**macOS (using Homebrew):**
```bash
brew install postgresql@16
brew services start postgresql@16
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

#### Install pgvector Extension

**macOS:**
```bash
brew install pgvector
```

**From Source (Linux/macOS):**
```bash
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

#### Create Database

```bash
# Create user and database
createdb instacart_db

# Connect to database
psql instacart_db

# Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

# Verify
\dx

# Exit psql
\q
```

### Step 3: Load Data into PostgreSQL

1. **Create tables and load CSV files:**

```bash
cd backend

# Create virtual environment (if not exists)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run data ingestion (adjust DATABASE_URL in .env first)
python ingest.py
```

The `ingest.py` script will:
- Create all necessary tables
- Load data from `data/clean/*.csv` files
- Create indexes for performance

### Step 4: Configure Environment Variables

Create `backend/.env` file:

```bash
cd backend
touch .env
```

Add the following:

```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/instacart_db

# OpenAI
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# Optional
DEBUG=True
EMBED_MAX_PRODUCTS=3000
TEMPERATURE=0.3
```

**Important**: Replace `username` and `password` with your PostgreSQL credentials.

### Step 5: Generate Embeddings

Generate vector embeddings for semantic search:

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate

python generate_postgres_embeddings.py
```

This will:
- Create `product_embeddings` table
- Generate embeddings for top N products (default: 3000)
- Create vector indexes for fast similarity search
- Take 5-15 minutes depending on number of products

### Step 6: Start Backend Server

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Option 1: Use start script
./start.sh

# Option 2: Manual start
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000

**Verify it's working:**
- Visit: http://localhost:8000/docs (API documentation)
- Visit: http://localhost:8000/health (Health check)

### Step 7: Start Frontend

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:5173 (or the port shown in terminal)

### Step 8: Use the Application

1. Open browser: http://localhost:5173
2. Start asking questions!
3. Examples:
   - "What are the top 10 products?"
   - "Find products similar to organic coffee"
   - "Show me breakfast products"
   - "What are the purchasing patterns?"
   - "Which products have high reorder rates?"

## 📁 Project Structure

```
InstacartMBA-AI/
├── backend/
│   ├── app/
│   │   ├── agents/          # AI agent orchestrator
│   │   │   ├── orchestrator.py
│   │   │   └── tools/       # Tool implementations
│   │   ├── models/          # Data models and schemas
│   │   ├── routers/         # API endpoints
│   │   ├── services/        # Business logic services
│   │   ├── utils/           # Utilities and prompts
│   │   ├── config.py        # Configuration
│   │   ├── database.py      # Database manager
│   │   └── main.py          # FastAPI app
│   ├── data/clean/          # Cleaned CSV files
│   ├── generate_postgres_embeddings.py  # Embedding generation
│   ├── ingest.py            # Data ingestion script
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Environment variables
│
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── utils/           # Utilities
│   │   └── App.tsx          # Main app component
│   ├── package.json         # Node dependencies
│   └── vite.config.ts       # Vite configuration
│
├── PROJECT_DOCUMENTATION.md # Comprehensive project docs
├── SYSTEM_DESIGN.md         # Architecture and design
└── README.md                # This file
```

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env`:

```env
# Database Connection
DATABASE_URL=postgresql://user:pass@localhost:5432/instacart_db

# OpenAI Settings
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4              # or gpt-3.5-turbo

# Application Settings
DEBUG=True                       # Enable debug mode
TEMPERATURE=0.3                  # LLM temperature (0.0-1.0)
EMBED_MAX_PRODUCTS=3000          # Max products to embed

# Memory Settings
MAX_CONVERSATION_HISTORY=50      # Max messages in history
MEMORY_TTL=3600                  # Session TTL in seconds
```

### Frontend Configuration

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

## 📚 API Documentation

Once the backend is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Key Endpoints

- `POST /api/chat/query` - Process user query
- `GET /api/chat/history/{session_id}` - Get conversation history
- `DELETE /api/chat/history/{session_id}` - Clear conversation
- `GET /api/schema` - Get database schema
- `GET /health` - Health check

## 🧪 Testing

### Test Backend

```bash
cd backend
source venv/bin/activate

# Run test script
python test_chatbot.py
```

### Test Frontend

```bash
cd frontend
npm run dev

# In browser, open developer console
# Check for any errors
```

## 🐛 Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError` or import errors
```bash
# Solution: Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate    # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Problem**: Database connection errors
```bash
# Solution: Check DATABASE_URL in .env
# Verify PostgreSQL is running
psql -l

# Test connection
psql $DATABASE_URL
```

**Problem**: pgvector extension not found
```bash
# Solution: Install pgvector
# See pgvector installation guide above
# Then run in psql:
psql instacart_db -c "CREATE EXTENSION vector;"
```

**Problem**: Port 8000 already in use
```bash
# Solution: Kill existing process
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn app.main:app --port 8001
```

### Frontend Issues

**Problem**: CORS errors
```bash
# Solution: Check backend CORS settings in app/main.py
# Ensure frontend URL is in CORS_ORIGINS
```

**Problem**: API connection errors
```bash
# Solution: Verify backend is running
curl http://localhost:8000/health

# Check VITE_API_URL in frontend/.env
```

**Problem**: `npm install` fails
```bash
# Solution: Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Embedding Generation Issues

**Problem**: Embeddings generation too slow
```bash
# Solution: Reduce EMBED_MAX_PRODUCTS in .env
EMBED_MAX_PRODUCTS=1000
```

**Problem**: Database size limit exceeded
```bash
# Solution: 
# 1. Reduce EMBED_MAX_PRODUCTS
# 2. Use local PostgreSQL instead of cloud service
# 3. Optimize vector dimensions (already optimized)
```

## 📖 Usage Examples

### Example Queries

**Statistical Queries:**
- "What are the top 10 most popular products?"
- "Show me products with highest reorder rates"
- "How many orders were placed on weekends?"

**Semantic Search:**
- "Find products similar to organic coffee"
- "Show me breakfast products"
- "What products are like yogurt?"

**Pattern Analysis:**
- "What are the purchasing patterns?"
- "When do customers order most frequently?"
- "Show me department performance statistics"

**Exploratory:**
- "What tables are in the database?"
- "Show me the schema"
- "What products are in the dairy department?"

**Comparisons:**
- "Compare the sales of different departments"
- "Which products have similar purchase frequencies?"

## 🚀 Production Deployment

### Backend Deployment

1. **Set Production Environment Variables:**
   ```env
   DEBUG=False
   DATABASE_URL=your_production_db_url
   OPENAI_API_KEY=your_key
   ```

2. **Use Production ASGI Server:**
   ```bash
   pip install gunicorn
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

3. **Set up Reverse Proxy (Nginx):**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Frontend Deployment

1. **Build for Production:**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy `dist/` folder to:**
   - Vercel
   - Netlify
   - AWS S3 + CloudFront
   - GitHub Pages

## 📝 Development

### Adding a New Tool

1. Create tool class in `backend/app/agents/tools/`
2. Implement `execute_for_intent()` method
3. Register tool in `orchestrator.py`
4. Update intent-to-tool mapping

### Adding a New Intent Type

1. Update `INTENT_CLASSIFICATION_PROMPT` in `utils/prompts.py`
2. Add intent to tool selection mapping in `orchestrator.py`
3. Create appropriate SQL patterns (if needed)

## 📄 Documentation

- **[PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md)**: Comprehensive project documentation covering goals, data sources, design choices, and challenges
- **[SYSTEM_DESIGN.md](SYSTEM_DESIGN.md)**: Detailed system architecture with flowcharts and diagrams
- **[README.md](README.md)**: This file - setup and usage guide

## 📄 License

[Your License Here]

## 🤝 Contributing

[Contributing Guidelines Here]

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check documentation in `PROJECT_DOCUMENTATION.md`
- See architecture in `SYSTEM_DESIGN.md`

---

**Version**: 1.0  
**Last Updated**: 2024

