# Vector RAG Implementation Guide

## Overview

This document describes the hybrid RAG system that combines **SQL-based retrieval** with **vector-based semantic search** for the Instacart MBA chatbot.

## Architecture

### Dual Retrieval System

```
User Query
    ↓
Intent Classification
    ↓
    ├─→ SQL Tool (Structured Data)
    │   • Aggregations
    │   • Statistics
    │   • Time patterns
    │
    ├─→ Semantic Search Tool (Vector RAG)
    │   • Similar products
    │   • Category search
    │   • Natural language matching
    │
    └─→ Synthesis & Response Generation
```

### Components

1. **Embedding Service** (`app/services/embedding_service.py`)
   - Manages product embeddings
   - ChromaDB vector store
   - OpenAI embeddings (text-embedding-3-small)

2. **Semantic Search Tool** (`app/agents/tools/semantic_search_tool.py`)
   - Semantic product search
   - Category-based search
   - Similarity matching
   - Enhanced with purchase statistics

3. **Agent Orchestrator** (`app/agents/orchestrator.py`)
   - Coordinates both SQL and vector search
   - Decides which tools to use based on intent
   - Synthesizes results from both sources

## Setup Instructions

### Step 1: Install Dependencies

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

This installs:
- `chromadb` - Vector database
- `langchain-chroma` - LangChain integration

### Step 2: Generate Product Embeddings

Run the embedding generation script:

```bash
python generate_embeddings.py
```

This will:
- Load all products from PostgreSQL
- Generate embeddings using OpenAI (cost: ~$5-10 for 50K products)
- Store in ChromaDB at `backend/chroma_db/`

**Expected output:**
```
============================================================
Product Embedding Generation
============================================================
Loading products from database...
Loaded 49688 products from database
Starting embedding generation...
Processing 49688 products in batches of 100
Processing batch 1 (1-100 of 49688)
Processing batch 2 (101-200 of 49688)
...
✓ Embedding generation completed!
Vector store now contains 49688 products
============================================================
```

### Step 3: Verify Setup

Check the vector store:

```python
from app.services.embedding_service import embedding_service

stats = embedding_service.get_collection_stats()
print(stats)
# Output: {'total_products': 49688, 'collection_name': 'instacart_products', 'status': 'ready'}
```

### Step 4: Start the API

```bash
uvicorn app.main:app --reload
```

## Usage Examples

### SQL-Only Queries (No Vector Search Needed)

```python
# Statistical queries
"What are the top 10 most popular products?"
"How many products are in each department?"
"What time of day do customers order the most?"

# These use SQL tool only
```

### Vector RAG Queries (Semantic Search)

```python
# Product similarity
"Find products similar to organic strawberries"
"Show me products like coffee"
"What products are similar to milk?"

# Category-based semantic search
"Show me breakfast foods"
"Find organic products in produce"
"What beverages are available?"

# Natural language descriptions
"Products for a vegetarian diet"
"Items for baking a cake"
"Healthy snack options"
```

### Hybrid Queries (Both SQL + Vector)

```python
# These use both tools
"Show me products similar to coffee and their purchase statistics"
"What are the most popular products in the breakfast category?"
"Find organic produce with the highest reorder rates"
```

## How It Works

### 1. Intent Classification

The agent classifies queries into categories:

```python
INTENTS = [
    "STATISTICAL",      # Uses SQL tool
    "SEMANTIC_SEARCH",  # Uses Vector RAG
    "HYBRID",           # Uses both
    "RECOMMENDATION",   # Uses Vector + SQL combined
    # ... more
]
```

### 2. Tool Selection

Based on intent, tools are selected:

```python
if intent == "SEMANTIC_SEARCH":
    tools = ["semantic_search_tool", "sql_tool"]
    
elif intent == "STATISTICAL":
    tools = ["sql_tool", "analysis_tool"]
    
elif intent == "HYBRID":
    tools = ["sql_tool", "semantic_search_tool", "analysis_tool"]
```

### 3. Execution

```python
# SQL Tool
results["sql_data"] = sql_tool.execute_query(...)

# Semantic Search Tool
results["semantic_results"] = semantic_search_tool.search_similar_products(...)

# Both execute in parallel for faster results
```

### 4. Synthesis

Results from both sources are combined:

```python
context = {
    "sql_data": [...],           # Statistical results
    "semantic_results": [...],    # Similar products with embeddings
}

response = llm.generate(context)
```

### 5. Response Generation

The LLM synthesizes results into a natural response:

```
User: "Find products similar to organic strawberries"

Results:
- Semantic: [organic blueberries, organic raspberries, ...]
- SQL: Purchase counts and statistics

Response: "Products similar to organic strawberries include:
  - Organic blueberries (similarity: 0.89, 45,234 purchases)
  - Organic raspberries (similarity: 0.85, 32,891 purchases)
  These fruits are commonly purchased together..."
```

## Semantic Search Features

### 1. Product Similarity Search

Find products semantically similar to a query:

```python
results = semantic_search_tool.search_similar_products(
    "organic coffee",
    limit=10
)
```

Returns products with:
- Similarity scores (0-1)
- Purchase statistics
- Department/aisle info

### 2. Category-Based Search

Search products by category using embeddings:

```python
results = semantic_search_tool.search_by_category(
    "breakfast foods",
    limit=10
)
```

### 3. Enhanced Results

Results are automatically enhanced with:
- Purchase counts
- Reorder rates
- Department information

## Configuration

### Embedding Model

Default: `text-embedding-3-small`

Change in `app/services/embedding_service.py`:

```python
self.embeddings = OpenAIEmbeddings(
    model="text-embedding-ada-002",  # Alternative model
    openai_api_key=settings.OPENAI_API_KEY
)
```

### Vector Store Location

Default: `backend/chroma_db/`

This is automatically created and persisted.

### Search Parameters

```python
# Number of results
semantic_search_tool.search_similar_products(query, limit=10)

# Filters (optional)
results = embedding_service.search_similar_products(
    query,
    top_k=10,
    filters={"department": "produce"}
)
```

## API Endpoints

### Chat Query with Vector RAG

```bash
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find products similar to organic strawberries",
    "session_id": "test"
  }'
```

### Expected Response

```json
{
  "response": "Products similar to organic strawberries include organic blueberries, organic raspberries...",
  "query_type": "SEMANTIC_SEARCH",
  "tools_used": ["semantic_search_tool", "sql_tool"],
  "data": {
    "semantic_results": [
      {
        "product_name": "Organic Strawberries",
        "similarity_score": 0.92,
        "purchase_count": 50234
      },
      ...
    ]
  }
}
```

## Troubleshooting

### Issue: "Vector store is empty"

**Solution:** Run embedding generation:
```bash
python generate_embeddings.py
```

### Issue: "Embedding generation fails"

**Check:**
1. OpenAI API key is set
2. Database is accessible
3. Products exist in database

### Issue: "Low similarity scores"

**Solutions:**
- Try different embedding models
- Adjust similarity threshold
- Check query phrasing

### Issue: "Slow search performance"

**Solutions:**
- Limit results (limit parameter)
- Use batch processing
- Consider indexing strategies

## Performance Metrics

### Embedding Generation

- **Products:** 49,688
- **Time:** ~10-15 minutes
- **Cost:** ~$5-10 (OpenAI API)
- **Storage:** ~50 MB (ChromaDB)

### Query Performance

- **SQL queries:** 10-100ms
- **Semantic search:** 50-200ms
- **Combined queries:** 100-300ms

## Best Practices

### 1. When to Use Which?

**Use SQL for:**
- Counts, aggregations, statistics
- Time-based patterns
- Exact matches
- Numerical analysis

**Use Vector RAG for:**
- Product similarity
- Category exploration
- Natural language queries
- Recommendations

**Use Both for:**
- Combined insights
- Statistics + similarity
- Deep analysis

### 2. Query Optimization

**Good:**
- "Find products similar to organic coffee with high reorder rates"
- "Show me breakfast items that are popular"
- "Products like milk with purchase statistics"

**Avoid:**
- Too vague: "Find stuff"
- Too specific: "Product ID 12345"
- Ambiguous: "Show me things"

### 3. Embedding Maintenance

Embeddings should be regenerated if:
- Product names change significantly
- New products are added (bulk)
- Search quality degrades

## Future Enhancements

1. **Incremental Updates**
   - Add new products without full regeneration
   - Update embeddings in real-time

2. **Hybrid Search**
   - Combine SQL filters with vector search
   - Metadata filtering

3. **Advanced Indexing**
   - HNSW indexing for faster search
   - GPU acceleration

4. **Caching**
   - Cache frequently searched queries
   - Reduce API calls

## Summary

The hybrid RAG system combines:
- ✅ **SQL queries** for structured data and statistics
- ✅ **Vector search** for semantic product matching
- ✅ **Intelligent tool selection** based on query intent
- ✅ **Result synthesis** from multiple sources
- ✅ **Enhanced responses** with statistics + similarity

This provides the best of both worlds: precision of SQL with the flexibility of semantic search!

