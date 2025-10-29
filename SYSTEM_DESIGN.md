# Instacart MBA AI Chatbot - System Design & Architecture

## System Architecture Flowchart

```
                                    ┌─────────────────────┐
                                    │   User Interface    │
                                    │  (React Frontend)   │
                                    │   Port: 3000        │
                                    └──────────┬──────────┘
                                               │
                                               │ HTTP POST
                                               │ /api/chat/query
                                               │
                                    ┌──────────▼──────────┐
                                    │   FastAPI Backend   │
                                    │   Port: 8000        │
                                    │  /api/chat/query    │
                                    └──────────┬──────────┘
                                               │
                                               │
                  ┌────────────────────────────┼────────────────────────────┐
                  │                            │                            │
                  │                            │                            │
        ┌─────────▼──────────┐      ┌─────────▼──────────┐      ┌─────────▼──────────┐
        │   RAG Service       │      │  Memory Service     │      │  Database Health   │
        │  (Orchestrator)    │      │  (In-Memory)        │      │      Check         │
        └─────────┬──────────┘      └────────────────────┘      └────────────────────┘
                  │
                  │
        ┌─────────▼──────────┐
        │   Chat Agent       │
        │  (Orchestrator)    │
        └─────────┬──────────┘
                  │
                  │ ┌──────────────────────────────────────┐
                  │ │  Step 1: Classify Intent             │
                  │ │  - STATISTICAL                       │
                  │ │  - EXPLORATORY                       │
                  │ │  - PATTERN                           │
                  │ │  - RECOMMENDATION                    │
                  │ │  - COMPARISON                        │
                  │ │  - SEMANTIC_SEARCH                   │
                  │ │  - HYBRID                            │
                  │ └──────────────────────────────────────┘
                  │
                  │ ┌──────────────────────────────────────┐
                  │ │  Step 2: Select Tools                │
                  │ │  (Based on Intent)                   │
                  │ └──────────────────────────────────────┘
                  │
                  │ ┌──────────────────────────────────────┐
                  │ │  Step 3: Execute Tools                │
                  │ └───────────┬──────────────────────────┘
                  │             │
      ┌───────────┼─────────────┼───────────────┬───────────────┬───────────────┐
      │           │             │               │               │               │
┌─────▼─────┐ ┌──▼─────┐ ┌──────▼──────┐ ┌──────▼──────┐ ┌──────▼──────┐
│ SQL Tool  │ │Schema  │ │ Analysis   │ │ Semantic   │ │Recommend-  │
│           │ │ Tool   │ │ Tool       │ │ Search     │ │ ation Tool │
└─────┬─────┘ └────────┘ └──────┬─────┘ │ Tool       │ └────────────┘
      │                         │       └──────┬─────┘
      │                         │             │
      │  ┌──────────────────────┼─────────────┘
      │  │                      │
      │  │         ┌────────────▼──────────┐
      │  │         │   PostgreSQL DB       │
      │  │         │   + pgvector          │
      │  │         │                       │
      │  │         │  ┌──────────────────┐ │
      │  │         │  │ products        │ │
      │  │         │  │ orders          │ │
      │  │         │  │ aisles          │ │
      │  │         │  │ departments     │ │
      │  │         │  │ order_products  │ │
      │  │         │  │ product_        │ │
      │  │         │  │   embeddings    │ │
      │  │         │  └──────────────────┘ │
      │  │         └───────────────────────┘
      │  │
      │  └──────────┐
      │             │
      │   ┌─────────▼──────────┐
      │   │ Semantic Search    │
      │   │ Embedding Model    │
      │   │ (SentenceTransform)│
      │   └─────────────────────┘
      │
      │ ┌──────────────────────────────────────┐
      │ │  Step 4: Aggregate Results           │
      │ └──────────────────────────────────────┘
      │
      │ ┌──────────────────────────────────────┐
      │ │  Step 5: Generate Response (LLM)     │
      │ │  - OpenAI GPT-4                      │
      │ │  - Context-aware prompt              │
      │ │  - Natural language generation       │
      │ └──────────────────────────────────────┘
      │
      │ ┌──────────────────────────────────────┐
      │ │  Step 6: Update Memory               │
      │ │  Step 7: Generate Suggestions        │
      │ └──────────────────────────────────────┘
      │
      │
┌─────▼─────────────────────────────────────┐
│         Response to Frontend              │
│  {                                       │
│    "response": "Natural language answer", │
│    "intent": "STATISTICAL",              │
│    "tools_used": ["sql_tool"],           │
│    "data": {...},                        │
│    "suggestions": ["...", "..."]         │
│  }                                       │
└──────────────────────────────────────────┘
```

## Detailed Layer Architecture

### Layer 1: Frontend (React)

```
┌─────────────────────────────────────────┐
│         React Application               │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │       ChatInterface.tsx            │ │
│  │  - State Management                │ │
│  │  - Message Rendering              │ │
│  │  - API Communication              │ │
│  └───────────────────────────────────┘ │
│              │                          │
│  ┌───────────┼───────────────────────┐ │
│  │           │                       │ │
│  │  ┌────────▼────────┐  ┌──────────▼──┐ │
│  │  │ ChatMessage.tsx │  │ ChatInput   │ │
│  │  └─────────────────┘  │ .tsx        │ │
│  │                        └─────────────┘ │
│  │                                        │
│  │  ┌─────────────────────────────────┐  │
│  │  │      api.ts (Axios)             │  │
│  │  │  - HTTP Client                  │  │
│  │  │  - Error Handling               │  │
│  │  └─────────────────────────────────┘  │
│  └─────────────────────────────────────────┘
```

### Layer 2: API Layer (FastAPI)

```
┌─────────────────────────────────────────┐
│         FastAPI Application             │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │      main.py                      │ │
│  │  - App Initialization             │ │
│  │  - Middleware (CORS)              │ │
│  │  - Router Registration            │ │
│  └──────────────┬────────────────────┘ │
│                 │                       │
│  ┌──────────────▼────────────────────┐ │
│  │      routers/chat.py              │ │
│  │  - POST /api/chat/query           │ │
│  │  - GET /api/chat/history/{id}     │ │
│  │  - DELETE /api/chat/history/{id}  │ │
│  └──────────────┬────────────────────┘ │
│                 │                       │
│  ┌──────────────▼────────────────────┐ │
│  │      services/rag_service.py     │ │
│  │  - process_query()                │ │
│  │  - Conversation Management        │ │
│  └───────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

### Layer 3: Agent Layer (Orchestrator)

```
┌─────────────────────────────────────────┐
│         Chat Agent                      │
│    (agents/orchestrator.py)             │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │  1. Classify Intent               │ │
│  │     - LLM-based classification    │ │
│  │     - Returns intent type         │ │
│  └──────────────┬────────────────────┘ │
│                 │                       │
│  ┌──────────────▼────────────────────┐ │
│  │  2. Select Tools                  │ │
│  │     - Based on intent             │ │
│  │     - LLM-based selection        │ │
│  │     - Fallback to defaults       │ │
│  └──────────────┬────────────────────┘ │
│                 │                       │
│  ┌──────────────▼────────────────────┐ │
│  │  3. Execute Tools                 │ │
│  │     - Parallel/Sequential exec   │ │
│  │     - Aggregate results          │ │
│  └──────────────┬────────────────────┘ │
│                 │                       │
│  ┌──────────────▼────────────────────┐ │
│  │  4. Generate Response             │ │
│  │     - LLM with context           │ │
│  │     - Natural language           │ │
│  └───────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

### Layer 4: Tool Layer

```
┌─────────────────────────────────────────────────────┐
│                  Tool Layer                          │
│                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────┐ │
│  │  SQL Tool    │  │ Schema Tool  │  │ Analysis  │ │
│  │              │  │              │  │ Tool      │ │
│  │ - Query gen  │  │ - Schema     │  │ - Patterns│ │
│  │ - Execution  │  │   info       │  │ - Stats   │ │
│  │ - Formatting │  │ - Tables     │  │ - Trends  │ │
│  └──────┬───────┘  └──────────────┘  └───────┬───┘ │
│         │                                   │      │
│  ┌──────▼───────────────────────────────────▼────┐ │
│  │       Semantic Search Tool                    │ │
│  │                                                │ │
│  │  1. Generate Query Embedding                  │ │
│  │     (SentenceTransformer)                     │ │
│  │                                                │ │
│  │  2. Vector Similarity Search                  │ │
│  │     (PostgreSQL pgvector)                     │ │
│  │                                                │ │
│  │  3. Join with Products Table                  │ │
│  │                                                │ │
│  │  4. Return Ranked Results                     │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │         Recommendation Tool                   │ │
│  │  - Generate insights                          │ │
│  │  - Suggest follow-ups                         │ │
│  └───────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

### Layer 5: Data Layer

```
┌──────────────────────────────────────────────────┐
│              PostgreSQL Database                  │
│                                                   │
│  ┌──────────────────────────────────────────────┐ │
│  │         Relational Tables                    │ │
│  │                                              │ │
│  │  ┌──────────┐  ┌──────────┐  ┌───────────┐ │ │
│  │  │products  │  │ orders   │  │ aisles    │ │ │
│  │  │          │  │          │  │           │ │ │
│  │  │- id      │  │- id      │  │- id       │ │ │
│  │  │- name    │  │- user_id │  │- name     │ │ │
│  │  │- aisle   │  │- dow     │  │           │ │ │
│  │  │- dept    │  │- hour    │  │           │ │ │
│  │  └──────────┘  └──────────┘  └───────────┘ │ │
│  │                                              │ │
│  │  ┌──────────┐  ┌──────────────────────┐   │ │
│  │  │depart-   │  │order_products_prior  │   │ │
│  │  │ments     │  │                      │   │ │
│  │  │          │  │- order_id            │   │ │
│  │  │- id      │  │- product_id          │   │ │
│  │  │- name    │  │- reordered           │   │ │
│  │  └──────────┘  └──────────────────────┘   │ │
│  └──────────────────────────────────────────────┘ │
│                                                   │
│  ┌──────────────────────────────────────────────┐ │
│  │       Vector Store (pgvector)                 │ │
│  │                                                │ │
│  │  ┌──────────────────────────────────────────┐ │ │
│  │  │     product_embeddings                   │ │ │
│  │  │                                          │ │ │
│  │  │  - product_id (PK, FK)                   │ │ │
│  │  │  - embedding (vector(384))               │ │ │
│  │  │  - created_at                            │ │ │
│  │  │                                          │ │ │
│  │  │  Index: IVFFlat                          │ │ │
│  │  │  Operator: <=> (cosine distance)         │ │ │
│  │  └──────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### Query Processing Flow

```
User Query
    │
    ▼
┌─────────────────┐
│  Frontend       │ ──► POST /api/chat/query
│  HTTP Request   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI Router │ ──► Extract message & session_id
│  /api/chat/query│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  RAG Service    │ ──► process_query()
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Chat Agent     │
│  Orchestrator   │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌──────────────┐
│ Intent │ │ Get History │
│ Class  │ │ from Memory  │
└───┬────┘ └──────┬───────┘
    │             │
    │      ┌──────▼────────┐
    │      │ Select Tools  │
    │      │ (based on     │
    │      │  intent)      │
    │      └──────┬────────┘
    │             │
    │      ┌──────▼────────┐
    │      │ Execute Tools │
    │      │ - SQL Tool    │
    │      │ - Semantic    │
    │      │ - Analysis    │
    │      └──────┬────────┘
    │             │
    │      ┌──────▼────────┐
    │      │ Aggregate    │
    │      │ Results       │
    │      └──────┬────────┘
    │             │
    │      ┌──────▼────────┐
    │      │ Generate      │
    │      │ Response (LLM)│
    │      └──────┬────────┘
    │             │
    │      ┌──────▼────────┐
    │      │ Update Memory │
    │      │ & Suggestions │
    │      └──────┬────────┘
    │             │
    └─────┬───────┘
          │
          ▼
    ┌─────────────┐
    │ JSON Response│
    └─────────────┘
```

### Semantic Search Flow

```
User Query: "Find products like coffee"
    │
    ▼
┌─────────────────────┐
│ SemanticSearchTool  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ SentenceTransformer │ ──► Generate embedding
│ all-MiniLM-L6-v2    │     (384 dimensions)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ PostgreSQL Query    │
│                     │
│ SELECT ...          │
│ FROM product_       │
│   embeddings pe     │
│ JOIN products p     │
│   ON pe.product_id  │
│   = p.product_id    │
│ ORDER BY            │
│   pe.embedding <=>  │
│   %s::vector        │
│ LIMIT 10            │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Results with        │
│ Similarity Scores   │
└─────────────────────┘
```

## Component Interactions

### Tool Execution Sequence

```
Orchestrator
    │
    ├─► SQLTool
    │   │
    │   └─► DatabaseManager
    │       └─► PostgreSQL (SQL queries)
    │
    ├─► SemanticSearchTool
    │   │
    │   ├─► SentenceTransformer (embedding)
    │   │
    │   └─► PostgreSQL (vector search)
    │
    ├─► AnalysisTool
    │   │
    │   └─► DatabaseManager
    │       └─► PostgreSQL (aggregations)
    │
    └─► RecommendationTool
        │
        └─► LLM (insight generation)
```

## System Boundaries

### Frontend Boundary
- **Technology**: React, TypeScript, Vite
- **Responsibility**: UI rendering, user interaction
- **Communication**: HTTP REST API
- **State**: Component-level state management

### Backend Boundary
- **Technology**: FastAPI, Python
- **Responsibility**: Request handling, orchestration
- **Communication**: REST endpoints, internal Python calls
- **State**: Conversation memory (in-memory)

### Data Boundary
- **Technology**: PostgreSQL, pgvector
- **Responsibility**: Data persistence, queries
- **Communication**: SQL, psycopg2
- **State**: Persistent database

### AI Boundary
- **Technology**: OpenAI API, SentenceTransformers
- **Responsibility**: Intent, response generation, embeddings
- **Communication**: HTTP API (OpenAI), local library (embeddings)
- **State**: Stateless (requests only)

---

**Document Version**: 1.0  
**Last Updated**: 2024

