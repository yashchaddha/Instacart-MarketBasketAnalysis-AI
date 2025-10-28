# Quick Reference Guide

## 🚀 Quick Start (3 Commands)

```bash
cd backend
source venv/bin/activate  # Or use ./start.sh
uvicorn app.main:app --reload
```

## 📡 API Endpoints

### Chat
- `POST /api/chat/query` - Send message
- `GET /api/chat/history/{session_id}` - Get history
- `DELETE /api/chat/history/{session_id}` - Clear history
- `GET /api/chat/health` - Check health

### Info
- `GET /health` - Global health
- `GET /api/schema` - Schema info
- `GET /docs` - API documentation

## 💬 Example Requests

### cURL
```bash
curl -X POST http://localhost:8000/api/chat/query \
  -H "Content-Type: application/json" \
  -d '{"message": "What are the top 5 products?", "session_id": "test"}'
```

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/chat/query",
    json={
        "message": "Tell me about popular products",
        "session_id": "my_session"
    }
)
print(response.json()["response"])
```

## 🔑 Environment Variables

```bash
# Required
DATABASE_URL=postgresql://user:pass@localhost:5432/db
OPENAI_API_KEY=your_key_here

# Optional
OPENAI_MODEL=gpt-4-turbo-preview
DEBUG=False
```

## 📝 File Locations

- **Main App**: `app/main.py`
- **Agent**: `app/agents/orchestrator.py`
- **Tools**: `app/agents/tools/`
- **API**: `app/routers/chat.py`
- **Config**: `app/config.py`
- **Database**: `app/database.py`

## 🧪 Testing

```bash
# Run tests
python test_chatbot.py

# Or use API docs
open http://localhost:8000/docs
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Module not found | `pip install -r requirements.txt` |
| Database error | Check `DATABASE_URL` in `.env` |
| OpenAI error | Verify `OPENAI_API_KEY` |
| Port in use | Change port in uvicorn command |

## 📚 Documentation

- **Setup**: `SETUP_GUIDE.md`
- **API Docs**: `README_API.md`
- **Summary**: `IMPLEMENTATION_SUMMARY.md`

## 🎯 Common Queries

```python
# Statistical
"What are the top 10 products?"
"How many products in produce?"

# Exploratory  
"Show me all departments"
"What's in beverages aisle?"

# Patterns
"What time do customers order?"
"Which day is busiest?"

# Recommendations
"What products go together?"
"Highest reorder rate products?"
```

## 🔧 Configuration

```python
# app/config.py
TEMPERATURE = 0.3           # Lower = more factual
MAX_TOKENS = 2000           # Response length
MAX_CONVERSATION_HISTORY = 50  # Memory limit
```

## 📊 Architecture

```
User Query
    ↓
Intent Classification
    ↓
Tool Selection (sql_tool, analysis_tool, etc.)
    ↓
Parallel Tool Execution
    ↓
Data Synthesis
    ↓
LLM Response Generation
    ↓
Return + Update Memory
```

## ✅ Health Check

```bash
curl http://localhost:8000/health
```

Expected: `{"status": "healthy", "database": true}`

---

**Need help?** Check `SETUP_GUIDE.md` for detailed instructions.

