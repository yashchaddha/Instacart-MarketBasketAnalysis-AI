# Instacart MBA AI Chatbot API

A conversational AI chatbot for analyzing Instacart market basket data using agentic RAG (Retrieval-Augmented Generation) with LangChain and FastAPI.

## 🌟 Features

- **Agentic RAG**: Intelligent agent that decides what data to retrieve and how to analyze it
- **Conversational**: Maintains context and conversation history across multiple turns
- **Multiple Retrieval Strategies**: SQL queries, schema exploration, pattern analysis, and recommendations
- **Real-time Insights**: Generate business insights from market basket data
- **Smart Tool Selection**: Automatically selects appropriate tools based on query intent

## 🏗️ Architecture

### Core Components

1. **Agent Orchestrator** (`app/agents/orchestrator.py`)
   - Central agent that coordinates all operations
   - Intent classification
   - Tool selection and execution
   - Response generation

2. **Tools** (`app/agents/tools/`)
   - `SQLTool`: Execute SQL queries on the database
   - `SchemaTool`: Explore database schema and metadata
   - `AnalysisTool`: Perform statistical analysis and pattern detection
   - `RecommendationTool`: Generate insights and recommendations

3. **RAG Service** (`app/services/rag_service.py`)
   - Orchestrates the entire RAG pipeline
   - Integrates agent with memory and retrieval
   - Manages conversation context

4. **Memory Service** (`app/services/memory_service.py`)
   - Manages conversation history
   - Session management
   - Context retention

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL database with Instacart data loaded
- OpenAI API key
- Redis (optional, for caching)

### Installation

1. **Clone the repository**

```bash
cd backend
```

2. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment**

```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Set up environment variables**

```bash
export DATABASE_URL="postgresql://username:password@localhost:5432/instacart_db"
export OPENAI_API_KEY="your_api_key_here"
export OPENAI_MODEL="gpt-4-turbo-preview"
```

### Running the API

```bash
# Development mode
uvicorn app.main:app --reload --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## 📡 API Endpoints

### Chat Endpoints

#### POST `/api/chat/query`
Send a message to the chatbot.

**Request:**
```json
{
  "message": "What are the top 10 most popular products?",
  "session_id": "user_123",
  "include_history": true,
  "stream": false
}
```

**Response:**
```json
{
  "response": "The top 10 most popular products are...",
  "session_id": "user_123",
  "query_type": "STATISTICAL",
  "data": { ... },
  "suggestions": [
    "What products are commonly bought together?",
    "Show me department statistics"
  ],
  "timestamp": "2024-01-15T10:30:00"
}
```

#### GET `/api/chat/history/{session_id}`
Get conversation history for a session.

#### DELETE `/api/chat/history/{session_id}`
Clear conversation history for a session.

#### GET `/api/chat/health`
Check chat service health.

### Info Endpoints

#### GET `/health`
Global health check.

#### GET `/api/schema`
Get database schema information.

## 💬 Example Queries

The chatbot can handle various types of queries:

### Statistical Queries
- "What are the top 10 most purchased products?"
- "How many products are in each department?"
- "What is the average number of items per order?"

### Exploratory Queries
- "What products are in the produce department?"
- "Show me all aisles"
- "What departments exist in the database?"

### Pattern Analysis
- "What time of day do customers order the most?"
- "Which day of the week has the most orders?"
- "Show me purchasing patterns"

### Recommendations
- "What products are frequently bought together?"
- "Which products have the highest reorder rate?"
- "Generate product recommendations"

### Comparative Queries
- "Compare the sales of different departments"
- "Which aisle has the most products?"
- "What is the reorder rate by department?"

## 🔧 Configuration

### Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: Model to use (default: gpt-4-turbo-preview)
- `DEBUG`: Enable debug mode (True/False)
- `REDIS_URL`: Redis connection string (optional)
- `MAX_CONVERSATION_HISTORY`: Max history length (default: 50)
- `TEMPERATURE`: LLM temperature (default: 0.3)

### Database Requirements

The database should have the following tables:
- `aisles`
- `departments`
- `products`
- `orders`
- `order_products_prior`

See `ingest.py` for schema details.

## 🧪 Testing

### Using cURL

```bash
# Query the chatbot
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the top 5 products?",
    "session_id": "test_session",
    "include_history": true
  }'
```

### Using Python

```python
import requests

response = requests.post(
    "http://localhost:8000/api/chat/query",
    json={
        "message": "Tell me about popular products",
        "session_id": "my_session",
        "include_history": True
    }
)

print(response.json())
```

## 📊 How It Works

### Agentic RAG Pipeline

1. **Query Reception**: User sends a natural language query
2. **Intent Classification**: Agent determines query intent (statistical, exploratory, etc.)
3. **Tool Selection**: Agent selects appropriate tools (SQL, analysis, schema, etc.)
4. **Data Retrieval**: Tools execute and retrieve relevant data
5. **Synthesis**: Agent combines multiple data sources
6. **Response Generation**: LLM generates conversational response
7. **Memory Update**: Conversation history is updated

### Agent Workflow

```
User Query
    ↓
Intent Classifier Agent → "STATISTICAL"
    ↓
Tool Selection Agent → ["sql_tool", "analysis_tool"]
    ↓
Execute Tools (Parallel)
    ↓
Synthesize Results
    ↓
Generate Conversational Response
    ↓
Update Memory
    ↓
Return Response with Suggestions
```

## 🛠️ Development

### Project Structure

```
backend/
├── app/
│   ├── agents/           # Agent implementations
│   │   ├── orchestrator.py
│   │   └── tools/        # Tool implementations
│   ├── models/           # Pydantic models
│   ├── routers/          # API routes
│   ├── services/         # Business logic
│   ├── utils/            # Utilities
│   ├── config.py         # Configuration
│   ├── database.py       # Database management
│   └── main.py           # FastAPI app
├── requirements.txt
└── README_API.md
```

### Adding New Tools

1. Create tool in `app/agents/tools/`
2. Implement tool interface
3. Register in `app/agents/orchestrator.py`
4. Update prompt templates in `app/utils/prompts.py`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

MIT License

## 🆘 Troubleshooting

### Common Issues

**"Database connection failed"**
- Check DATABASE_URL is correct
- Ensure PostgreSQL is running
- Verify database exists and has data

**"OpenAI API error"**
- Check OPENAI_API_KEY is set
- Verify API key is valid
- Check rate limits

**"Module not found"**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

## 🎯 Future Enhancements

- [ ] Streaming responses
- [ ] WebSocket support
- [ ] Vector search for semantic similarity
- [ ] Advanced caching with Redis
- [ ] Multi-modal support
- [ ] Integration with visualization tools
- [ ] Custom LLM provider support

## 📞 Support

For issues and questions, please open a GitHub issue.

