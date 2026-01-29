## 🚀 Overview
This project is a fully functional **Retrieval-Augmented Generation (RAG)** API built with **FastAPI**. It allows users to upload PDF documents and ask questions about their content in natural language. The system retrieves relevant context from the document and generates accurate, context-aware answers using OpenAI's GPT-4o.

I built this project to understand the underlying architecture of modern LLM applications, specifically focusing on vector embeddings, semantic search, and backend API development.

## ⚙️ Architecture & Workflow

The application follows a standard RAG pipeline:

1.  **Ingestion:** Users upload a PDF via the `/upload` endpoint.
2.  **Processing:**
    * The file is loaded using `PyPDFLoader`.
    * Text is split into manageable chunks using `RecursiveCharacterTextSplitter` to optimize context windows.
3.  **Embedding & Storage:**
    * Chunks are converted into vector embeddings using `text-embedding-3-large` (3072 dimensions).
    * Vectors are stored in a **Qdrant** vector database for high-speed similarity search.
4.  **Retrieval & Generation:**
    * When a user asks a question via `/chat`, the query is embedded.
    * A cosine similarity search finds the top 3 most relevant document chunks.
    * These chunks are fed into **GPT-4o** as system context to generate a precise answer.



## 🛠️ Tech Stack
* **Language:** Python
* **Framework:** FastAPI (for high-performance async endpoints)
* **Vector Database:** Qdrant (local instance via Docker)
* **LLM Orchestration:** LangChain
* **Models:** OpenAI GPT-4o (Reasoning), text-embedding-3-large (Embeddings)
* **Utilities:** Pydantic (Data Validation), PyPDFLoader


## ⚡ Key Features
* **Production-Ready Security:** Implements modular CORS (Cross-Origin Resource Sharing) middleware settings via `security.py`, pre-configured to allow secure communication with frontend clients (e.g., Streamlit on port 8501).
* **Automated Database Setup:** The app automatically checks for the Qdrant collection on startup and creates it if missing, preventing 404 errors.
* **Dynamic File Handling:** robust upload handler that processes files and cleans up temporary storage immediately after ingestion.
* **Context-Aware Responses:** uses top-k similarity search to provide sources (page numbers) alongside answers.