# Setup Guide: Instacart MBA AI Chatbot

Complete setup guide to get your agentic RAG chatbot up and running.

## 📋 Prerequisites

Before you begin, ensure you have:

1. **Python 3.11+** installed
2. **PostgreSQL** running with the Instacart database loaded
3. **OpenAI API Key** (get one from https://platform.openai.com/api-keys)
4. **Git** (optional, for version control)

## 🚀 Quick Start

### Step 1: Navigate to Backend Directory

```bash
cd backend
```

### Step 2: Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

Create a `.env` file in the backend directory:

```bash
cp .env.example .env
```

Edit `.env` and set these variables:

```env
# Required
DATABASE_URL=postgresql://username:password@localhost:5432/instacart_db
OPENAI_API_KEY=your_openai_api_key_here

# Optional
OPENAI_MODEL=gpt-4-turbo-preview
DEBUG=False
```

**Important:** Replace the values with your actual:
- Database credentials
- OpenAI API key

### Step 5: Verify Database Connection

Ensure your PostgreSQL database is loaded with data:

```bash
# Check if data exists
python -c "from app.database import db_manager; print(db_manager.health_check())"
```

If you haven't loaded the data yet, run:

```bash
python ingest.py
```

### Step 6: Start the API

**Option A: Using the startup script**

```bash
./start.sh
```

**Option B: Using uvicorn directly**

```bash
uvicorn app.main:app --reload --port 8000
```

### Step 7: Test the API

Open your browser and visit:

- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **Schema Info:** http://localhost:8000/api/schema

## 🧪 Testing the Chatbot

### Using the API Documentation

1. Go to http://localhost:8000/docs
2. Find the `/api/chat/query` endpoint
3. Click "Try it out"
4. Enter your query:

```json
{
  "message": "What are the top 10 most popular products?",
  "session_id": "test_session",
  "include_history": true,
  "stream": false
}
```

5. Click "Execute"
6. View the response!

### Using Python

Create a test script `test_chatbot.py`:

```python
import requests
import json

# Test query
response = requests.post(
    "http://localhost:8000/api/chat/query",
    json={
        "message": "Tell me about the most popular products in the produce department",
        "session_id": "my_session",
        "include_history": True
    }
)

print(json.dumps(response.json(), indent=2))
```

Run it:

```bash
python test_chatbot.py
```

### Using cURL

```bash
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the top 5 products?",
    "session_id": "test_session"
  }'
```

## 📝 Example Queries to Try

Try these queries to see what the chatbot can do:

```python
# Statistical queries
"What are the top 10 most purchased products?"
"How many products are in the produce department?"
"What is the average number of items per order?"

# Exploratory queries
"Show me all departments"
"What products are in the beverages aisle?"
"List all aisles in the store"

# Pattern analysis
"What time of day do customers order the most?"
"Which day of the week has the most orders?"
"Show me purchasing patterns"

# Recommendations
"What products are frequently bought together?"
"Which products have the highest reorder rate?"
"Show me the most popular product combinations"

# Comparative queries
"Compare sales across departments"
"Which aisle has the most variety?"
"What is the busiest ordering hour?"
```

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError"

**Solution:** Ensure virtual environment is activated and dependencies are installed:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "Connection refused" when connecting to database

**Solution:** 
1. Check PostgreSQL is running: `pg_isready`
2. Verify DATABASE_URL in .env is correct
3. Test connection: `psql $DATABASE_URL`

### Issue: "OpenAI API error"

**Solution:**
1. Check OPENAI_API_KEY is set: `echo $OPENAI_API_KEY`
2. Verify the key is valid in your OpenAI account
3. Check your API usage limits

### Issue: "No data in database"

**Solution:** Load the data first:

```bash
cd backend
python ingest.py
```

This will load all cleaned CSV files into PostgreSQL.

## 📊 Project Structure

```
backend/
├── app/
│   ├── agents/           # AI agent implementations
│   │   ├── orchestrator.py    # Main agent
│   │   └── tools/             # Agent tools
│   │       ├── sql_tool.py
│   │       ├── schema_tool.py
│   │       ├── analysis_tool.py
│   │       └── recommendation_tool.py
│   ├── models/           # Data models
│   │   ├── schemas.py
│   │   └── memory.py
│   ├── routers/          # API routes
│   │   └── chat.py
│   ├── services/         # Business logic
│   │   ├── memory_service.py
│   │   └── rag_service.py
│   ├── utils/            # Utilities
│   │   └── prompts.py
│   ├── config.py         # Configuration
│   ├── database.py       # Database management
│   └── main.py           # FastAPI app
├── requirements.txt
├── .env.example
├── README_API.md
└── start.sh
```

## 🎯 Next Steps

### 1. Customize Prompts

Edit `app/utils/prompts.py` to customize the AI's behavior and responses.

### 2. Add New Tools

Create new tools in `app/agents/tools/` for specialized analysis.

### 3. Enhance Memory

Extend `app/services/memory_service.py` to add long-term memory or Redis integration.

### 4. Add Authentication

Implement user authentication for production use.

### 5. Build Frontend

Create a frontend interface (React, Vue, etc.) to interact with the chatbot.

## 🔧 Configuration Options

Edit `app/config.py` to configure:

- `TEMPERATURE`: LLM creativity (0.0-1.0)
- `MAX_TOKENS`: Maximum response length
- `MAX_CONVERSATION_HISTORY`: Conversation memory length
- `MEMORY_TTL`: Session expiration time

## 📞 Support

For issues:
1. Check logs in terminal
2. Review error messages
3. Consult README_API.md
4. Check OpenAI API status: https://status.openai.com

## ✅ Verification Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed
- [ ] .env file configured
- [ ] Database is running and loaded with data
- [ ] OpenAI API key is valid
- [ ] API server starts without errors
- [ ] Can access http://localhost:8000/docs
- [ ] Health check returns "healthy"
- [ ] Test query works

## 🎉 You're Ready!

Once all steps are complete, you should have a fully functional agentic RAG chatbot for Instacart market basket analysis!

Start experimenting with different queries and explore the capabilities of your chatbot.

