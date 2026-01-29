import shutil
import os
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from dotenv import load_dotenv

# LangChain & Qdrant Libraries
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from openai import OpenAI
from qdrant_client import QdrantClient, models 

from security import setup_cors

load_dotenv()

openai_client = OpenAI()
embedding_model = OpenAIEmbeddings(model="text-embedding-3-large")

client = QdrantClient(url="http://localhost:6333")

if not client.collection_exists("learning_rag"):
    print("⚠️ Collection 'learning_rag' not found. Creating it now...")
    client.create_collection(
        collection_name="learning_rag",
        vectors_config=models.VectorParams(
            size=3072, # Size for text-embedding-3-large
            distance=models.Distance.COSINE
        )
    )
    print("✅ Collection created!")

vector_db = QdrantVectorStore(
    client=client,
    collection_name="learning_rag",
    embedding=embedding_model,
)

app = FastAPI()
setup_cors(app)

class ChatRequest(BaseModel):
    query: str

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        loader = PyPDFLoader(temp_filename)
        docs = loader.load()
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, 
            chunk_overlap=400
        )
        chunks = text_splitter.split_documents(docs)
        
        # Add to existing DB
        vector_db.add_documents(chunks)
        
        return {"status": "success", "chunks_added": len(chunks)}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}
        
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    user_query = request.query
    
    search_results = vector_db.similarity_search(query=user_query, k=3)
    
    context_text = "\n\n".join([
        f"Page Content: {result.page_content}\n"
        f"Page Number: {result.metadata.get('page_label', 'Unknown')}" 
        for result in search_results
    ])
    
    SYSTEM_PROMPT = f"""
    You are a helpful AI Assistant. Answer based on the context provided.
    
    Context:
    {context_text}
    """

    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ]
    )

    return {"answer": response.choices[0].message.content}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)