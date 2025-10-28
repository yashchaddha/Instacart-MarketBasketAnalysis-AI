# Changelog

## [2.0.0] - Vector RAG Implementation (Current)

### ✨ New Features

#### Vector RAG & Semantic Search
- **Embedding Service** (`app/services/embedding_service.py`)
  - Generate product embeddings using OpenAI
  - Manage ChromaDB vector store
  - Semantic similarity search
  - Category-based product search

- **Semantic Search Tool** (`app/agents/tools/semantic_search_tool.py`)
  - Find similar products using embeddings
  - Search by category/department
  - Enhanced results with purchase statistics
  - Natural language product discovery

- **Hybrid Query Support**
  - Automatically uses SQL + Vector search when needed
  - Intelligent tool selection based on query intent
  - Combines statistics with semantic similarity
  - Enhanced responses with both data sources

#### New Intent Types
- `SEMANTIC_SEARCH` - For product similarity queries
- `HYBRID` - For queries needing both SQL and vector search
- Updated intent classification prompts

#### Embedding Generation
- `generate_embeddings.py` - One-time script to populate vector store
- Batch processing for efficient embedding generation
- Cost-effective OpenAI API usage (~$5-10 for 50K products)

### 🔧 Enhancements

- Updated agent orchestrator to support semantic search
- Enhanced data summarization to include vector results
- Smart tool selection for optimal query processing
- Better context synthesis from multiple sources

### 📦 Dependencies

**Added:**
- `chromadb==0.4.22` - Vector database
- `langchain-chroma==0.1.2` - LangChain integration

### 📝 Documentation

- `VECTOR_RAG_GUIDE.md` - Complete guide to vector RAG
- `VECTOR_RAG_IMPLEMENTATION.md` - Implementation details
- `START_HERE.md` - Quick start guide
- `CHANGELOG.md` - This file

### 🐛 Fixes

- Fixed tool execution in orchestrator
- Improved error handling in semantic search
- Better handling of empty vector stores

---

## [1.0.0] - Initial Release

### ✨ Features

#### Agentic Architecture
- **Agent Orchestrator** - Intelligent query processing
- **Intent Classification** - Automatic intent detection
- **Tool Selection** - Smart tool selection based on query
- **Multi-tool Execution** - Parallel tool execution

#### Tools Implemented
- **SQL Tool** - Execute SQL queries on PostgreSQL
- **Schema Tool** - Explore database schema and metadata
- **Analysis Tool** - Statistical analysis and pattern detection
- **Recommendation Tool** - Generate insights and recommendations

#### Conversational AI
- **Memory Service** - Session-based conversation history
- **Context Retention** - Multi-turn context awareness
- **Conversation Management** - Automatic session management

#### FastAPI API
- RESTful API endpoints
- Chat query endpoint
- Conversation history management
- Health checks and monitoring

#### Database Integration
- PostgreSQL connection pooling
- Efficient data retrieval
- Schema management
- Query execution

### 📦 Dependencies

- FastAPI & Uvicorn
- LangChain ecosystem
- OpenAI integration
- PostgreSQL (psycopg2)
- Pydantic
- And more...

### 📝 Documentation

- API documentation
- Setup guide
- Implementation summary
- Quick reference

