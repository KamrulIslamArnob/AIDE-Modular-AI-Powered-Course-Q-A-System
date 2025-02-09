# AIDE: Modular AI-Powered Course Q&A System

## Overview
AIDE is a modular, scalable FastAPI-based backend for orchestrating course-specific AI agents. It leverages LangChain, Gemini LLM, Pinecone vector DB, and a dynamic classifier to answer course-related queries, check question recurrence, and fetch previous questions. The architecture is designed for extensibility, maintainability, and robust semantic search.

---

## Architecture

```
             ┌─────────────────────────────┐
             │      FastAPI Frontend       │
             └─────────────┬───────────────┘
                           ▼
                ┌────────────────────┐
                │   LangGraph Agent  │  ←─ Controls the flow
                └──────┬─────────────┘
                       ▼
        ┌──────────── Course Router Node ────────────┐
        │ Uses keyword/embedding classifier          │
        └───────┬────────┬────────────┬──────────────┘
                ▼        ▼            ▼
             Math     Physics       CS
         (LangChain) (LangChain) (LangChain)
           RAG Agent   RAG Agent   RAG Agent
                │        │            │
          Vector DB   Vector DB   Vector DB
```

- **FastAPI Frontend**: Exposes REST endpoints for queries, agent creation, etc.
- **LangGraph Agent**: Orchestrates the flow, intent detection, and fallback logic.
- **Course Router Node**: Classifies queries to the correct course agent using both keyword and embedding-based classifiers.
- **RAG Agents**: Each course (e.g., Math, Physics, CS) has its own Retrieval-Augmented Generation (RAG) agent using LangChain and Pinecone.
- **Vector DB**: Pinecone is used for semantic search and question recurrence.

---

## Features
- **Dynamic Query Preprocessing**: Uses Gemini LLM to extract the core question from user queries for robust recurrence and classification.
- **Modular MVC Structure**: Each domain (agent, classifier, etc.) is split into routes, services, and models for maintainability.
- **Course-Specific Agents**: Each course has its own RAG agent and vector DB namespace.
- **Intent & Course Classification**: LLM-powered intent and course classifiers for flexible, accurate routing.
- **Admin Tools**: Easily add new course agents and upload course materials.
- **Startup Orchestration**: On startup, all agents and classifiers are registered and ready for use.
- **Supabase Integration**: For agent metadata and user management.

---

## Quickstart

1. **Clone the repository**
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure environment variables**
   - Create a `.env` file in the root directory with:
     ```env
     GEMINI_API_KEY=your_gemini_api_key
     SUPABASE_URL=your_supabase_url
     SUPABASE_KEY=your_supabase_key
     PINECONE_API_KEY=your_pinecone_api_key
     PINECONE_ENV=your_pinecone_env
     ```
4. **Run the FastAPI server**
   ```bash
   fastapi dev main.py
   ```
5. **Access the API docs**
   - Visit [http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger UI.

---

## API Usage Examples

### Create a New Course Agent
`POST /admin/create_agent`
- **Form Data:**
  - `name`: Course name (e.g., "CSE1111")
  - `description`: Description of the course
  - `examples`: Example queries (list of strings)
  - `files`: PDF files containing course materials

**Example (using curl):**
```bash
curl -X POST "http://localhost:8000/admin/create_agent" \
  -F "name=CSE1111" \
  -F "description=Intro to Programming" \
  -F "examples=What is a variable?" \
  -F "examples=Explain loops." \
  -F "files=@/path/to/CSE1111_Final.pdf"
```

### Query the System
`POST /query`
- **Body:**
  - `query`: The user's question or request

**Example:**
```bash
curl -X POST "http://localhost:8000/query" -H "Content-Type: application/json" -d '{"query": "What is a variable?"}'
```

**Response:**
```json
{
  "answer": "A variable is ...",
  "course": "CSE1111",
  "isCourseDetected": true
}
```

---

## Query Flow Explained
1. **User sends a query to `/query`.**
2. **Intent Classifier** (LLM) determines if the query is:
   - Fetch previous questions
   - Check recurrence
   - General course query
   - General chat
3. **Course Classifier** (LLM) identifies the most relevant course.
4. **Course Router Node** routes the query to the correct RAG agent.
5. **RAG Agent** retrieves relevant context from Pinecone and generates an answer.
6. **Fallback Agent** handles chit-chat or out-of-scope queries.

---

## Environment Variables
- `GEMINI_API_KEY`: Google Gemini API key for LLM and embeddings
- `SUPABASE_URL`, `SUPABASE_KEY`: Supabase credentials for metadata and user management
- `PINECONE_API_KEY`, `PINECONE_ENV`: Pinecone credentials for vector DB

---

## Troubleshooting
- **Circular Import Error:**
  - Ensure all utility functions (like `preprocess_query_with_llm`) are imported from config modules, not from services/routes.
- **No answer or fallback only:**
  - Check that the course agent is registered and the course materials are uploaded.
- **Vector DB not updating:**
  - Ensure Pinecone API key and environment are correct and the index is created.
- **LLM not responding:**
  - Check your Gemini API key and network access.

---

## Extending the System
- **Add a new course**: Use the `/admin/create_agent` endpoint with course materials and example queries.
- **Add new logic**: Add new routes/services in the appropriate module and include the router in `main.py`.
- **Swap LLMs or Vector DBs**: Update the config files in `configs/llm` or `configs/pinecone`.
- **Add new endpoints**: Follow the modular MVC pattern—create a new route, service, and (optionally) model.
- **Customize fallback/intent logic**: Edit the prompt templates in the classifier or agent registry.

---

## Major Components Explained
- **main.py**: FastAPI app, includes routers, and handles startup logic.
- **modules/agent/agent_registry.py**: Manages all course agents, fallback agent, and Pinecone logic.
- **modules/agent/services/**: Contains business logic for agent creation, query handling, routing, and startup.
- **modules/agent/routes/**: Contains FastAPI route definitions for admin and query endpoints.
- **modules/agent/singletons.py**: Ensures a single instance of registry/classifier is used everywhere.
- **modules/classifier/**: LLM-powered intent and course classifiers.
- **configs/llm/gemini_config.py**: Gemini LLM, embedding, and dynamic query preprocessing.
- **utils/extract_and_chunk.py**: PDF/text extraction and chunking utilities.

---

## Credits
- Built with [FastAPI](https://fastapi.tiangolo.com/), [LangChain](https://www.langchain.com/), [Pinecone](https://www.pinecone.io/), [Gemini LLM](https://ai.google.dev/gemini-api), and [Supabase](https://supabase.com/).

---

## License
MIT License 