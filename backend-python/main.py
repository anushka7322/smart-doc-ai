from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from rag_service import process_pdf_and_store, answer_question
from nlp_service import detect_intent, process_with_intent
import os
from search_service import hybrid_search


app = FastAPI(title="Smart Document AI", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

os.makedirs("uploaded_docs", exist_ok=True)

@app.get("/")
def home():
    return {
        "message": "Smart Document AI is running!",
        "status": "success"
    }

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    file_path = f"uploaded_docs/{file.filename}"
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    process_pdf_and_store(file_path)
    return {
        "message": "PDF processed by AI successfully!",
        "filename": file.filename,
        "status": "success"
    }

@app.post("/ask")
async def ask_question(question: str):
    answer = answer_question(question)
    return {
        "question": question,
        "answer": answer,
        "status": "success"
    }

@app.post("/smart-ask")
async def smart_ask(question: str):
    intent = detect_intent(question)
    answer = answer_question(question)
    return {
        "question": question,
        "intent": intent,
        "answer": answer,
        "status": "success"
    }

@app.post("/search")
async def search_documents(query: str):
    results = hybrid_search(query)
    return {
        "query": query,
        "vector_results": results["vector_results"],
        "keyword_results": results["keyword_results"],
        "combined_results": results["combined"],
        "status": "success"
    }