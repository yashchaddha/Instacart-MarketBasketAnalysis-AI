# 🚀 Vector RAG + SQL Hybrid System - Quick Start

## What You Have Now

A **hybrid RAG chatbot** that combines:
- ✅ **SQL-based retrieval** - For statistical queries and structured data
- ✅ **Vector-based semantic search** - For product similarity and natural language queries
- ✅ **Intelligent tool selection** - Automatically chooses the best retrieval method
- ✅ **Hybrid queries** - Can use both SQL and vector search together

## Quick Start (3 Steps)

### Step 1: Generate Product Embeddings ⚠️ REQUIRED

This is a one-time setup:

```bash
cd backend

# Make sure you have the OpenAI API key set
export OPENAI_API_KEY="your-api-key-here"

# Generate embeddings (takes ~10-15 minutes, costs ~$5-10)
python generate_embeddings.py
```

This will:
- Load all 49,688 products from your PostgreSQL database
- Generate embeddings using OpenAI's text-embedding-3-small
- Store them in ChromaDB at `backend/chroma_db/`
- Make semantic search ready to use

**Expected Output:**
```
============================================================
Product Embedding Generation
============================================================
Loading products from database...
Loaded 49688 products from database
Starting embedding generation...
Processing batch 1 (1-100 of 49688)
...
✓ Embedding generation completed!
============================================================
```

### Step 2: Install Dependencies

```bash
source venv/bin/activate
pip install -r requirements.txt
```

This installs:
- `chromadb` - Vector database
- `langchain-chroma` - LangChain integration

### Step 3: Start the API

```bash
uvicorn app.main:app --reload --port 8000
```

Visit: http://localhost:8000/docs

## Test It Out

### Test 1: SQL Query (Uses SQL Tool)

```bash
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the top 10 most popular products?",
    "session_id": "test1"
  }'
```

**Expected:** Statistical results from SQL

### Test 2: Semantic Search (Uses Vector RAG)

```bash
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find products similar to organic strawberries",
    "session_id": "test2"
  }'
```

**Expected:** Semantically similar products with scores

### Test 3: Hybrid Query (Uses Both!)

```bash
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me breakfast products with their popularity stats",
    "session_id": "test3"
  }'
```

**Expected:** Semantic search results + purchase statistics

## Query Examples

### SQL-Only (Statistical)

```python
"What are the top 10 products?"
"How many products in each department?"
"What time do customers order the most?"
"Show me department statistics"
```

### Vector RAG (Semantic)

```python
"Find products similar to coffee"
"Show me breakfast foods"
"Products for a vegetarian diet"
"What's similar to organic strawberries?"
```

### Hybrid (Both)

```python
"Show popular products similar to coffee"
"Breakfast items with high reorder rates"
"Organic products in produce with statistics"
```

## Architecture

```
Query → Intent Detection → Tool Selection → Execution → Synthesis → Response

Tools Available:
├── sql_tool         → Statistics, aggregations, counts
├── schema_tool      → Database exploration
├── analysis_tool    → Pattern detection
├── semantic_search_tool  → Product similarity (NEW!)
└── recommendation_tool   → Insights generation
```

## Files

### Core Implementation
- `app/services/embedding_service.py` - Embedding generation and management
- `app/agents/tools/semantic_search_tool.py` - Semantic search tool
- `app/agents/orchestrator.py` - Updated to use both tools
- `generate_embeddings.py` - One-time embedding generation

### Documentation
- `VECTOR_RAG_GUIDE.md` - Complete guide
- `VECTOR_RAG_IMPLEMENTATION.md` - Implementation details
- `START_HERE.md` - This file

## How It Works

### 1. Intent Classification

The agent classifies your query:

```python
"What are the top products?" → STATISTICAL → Uses SQL
"Find products like coffee" → SEMANTIC_SEARCH → Uses Vector
"Show breakfast stats" → HYBRID → Uses Both!
```

### 2. Tool Selection

Based on intent, tools are selected:

```python
STATISTICAL → [sql_tool, analysis_tool]
SEMANTIC_SEARCH → [semantic_search_tool, sql_tool]
HYBRID → [sql_tool, semantic_search_tool, analysis_tool]
```

### 3. Execution

Tools execute in parallel:

```python
# SQL Tool
sql_results = sql_tool.execute("TOP 10 products")

# Semantic Search Tool  
vector_results = semantic_search_tool.search("coffee", limit=10)

# Both combine into context
context = {
    "sql_data": sql_results,
    "semantic_results": vector_results
}
```

### 4. Synthesis & Response

LLM combines results into natural response:

```
"Products similar to coffee include:
- Coffee Filters (similarity: 0.89, purchased 45,234 times)
- Coffee Creamer (similarity: 0.85, 32,891 purchases)
- Coffee Grounds (similarity: 0.82, 28,456 purchases)

These products are frequently bought together."
```

## Troubleshooting

### Issue: "Vector store is empty"

**Solution:**
```bash
python generate_embeddings.py
```

### Issue: "Embedding generation fails"

**Check:**
1. OpenAI API key is set: `export OPENAI_API_KEY="..."`
2. Database is accessible
3. Products exist in database

**Verify:**
```bash
# Check database
python -c "from app.database import db_manager; print(db_manager.health_check())"

# Check ChromaDB
python -c "from app.services.embedding_service import embedding_service; print(embedding_service.get_collection_stats())"
```

### Issue: "Import errors"

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## What's Different Now

### Before (SQL Only)

❌ Need exact product names  
❌ Limited keyword matching  
❌ Can't find "similar" products  
❌ Hard category exploration

### After (Hybrid SQL + Vector)

✅ Natural language product search  
✅ Semantic similarity matching  
✅ Category-based exploration  
✅ Enhanced with statistics  
✅ Intelligent tool selection  
✅ Best of both worlds!

## Performance

- **Embedding Generation:** 10-15 minutes, ~$5-10 cost
- **SQL Queries:** 10-100ms
- **Semantic Search:** 50-200ms  
- **Hybrid Queries:** 100-300ms

## Next Steps

1. ✅ Run embedding generation
2. ✅ Start the API
3. ✅ Test semantic queries
4. ✅ Explore the API docs at /docs
5. 🎉 Enjoy your hybrid RAG chatbot!

## Documentation

- `VECTOR_RAG_GUIDE.md` - Complete usage guide
- `VECTOR_RAG_IMPLEMENTATION.md` - Technical details
- `README_API.md` - API documentation
- `SETUP_GUIDE.md` - Setup instructions

---

**Ready? Run embedding generation now!**

```bash
python generate_embeddings.py
```

Then start the API and test it! 🚀

