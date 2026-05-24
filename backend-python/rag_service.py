import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX = os.getenv("PINECONE_INDEX")

embedding_model = SentenceTransformer("all-mpnet-base-v2")

def process_pdf_and_store(pdf_path: str):
    print(f"Reading PDF: {pdf_path}")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    print(f"PDF has {len(documents)} pages")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")

    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(PINECONE_INDEX)

    vectors = []
    for i, chunk in enumerate(chunks):
        vector = embedding_model.encode(chunk.page_content).tolist()
        vectors.append({
            "id": f"chunk_{i}",
            "values": vector,
            "metadata": {
                "text": chunk.page_content,
                "page": chunk.metadata.get("page", 0)
            }
        })

    index.upsert(vectors=vectors)
    print(f"Stored {len(vectors)} vectors in Pinecone!")
    return True

def answer_question(question: str):
    print(f"Question: {question}")

    question_vector = embedding_model.encode(question).tolist()

    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(PINECONE_INDEX)

    results = index.query(
        vector=question_vector,
        top_k=3,
        include_metadata=True
    )

    relevant_text = ""
    for match in results.matches:
        relevant_text += match.metadata["text"] + "\n\n"

    client = Groq(api_key=GROQ_API_KEY)
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. Answer only based on the document context provided."
            },
            {
                "role": "user",
                "content": f"Document context:\n{relevant_text}\n\nQuestion: {question}"
            }
        ],
        model="llama-3.3-70b-versatile",
    )

    answer = chat_completion.choices[0].message.content
    print(f"Answer: {answer}")
    return answer