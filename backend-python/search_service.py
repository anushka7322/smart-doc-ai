import os
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX = os.getenv("PINECONE_INDEX")

es = Elasticsearch("http://localhost:9200")
embedding_model = SentenceTransformer("all-mpnet-base-v2")

def index_document_to_elastic(doc_id: str, text: str, filename: str):
    es.index(
        index="documents",
        id=doc_id,
        body={
            "text": text,
            "filename": filename
        }
    )
    print(f"Indexed to Elasticsearch: {doc_id}")

def hybrid_search(query: str, top_k: int = 3):
    print(f"Hybrid search for: {query}")

    query_vector = embedding_model.encode(query).tolist()
    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(PINECONE_INDEX)

    vector_results = index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True
    )

    keyword_results = es.search(
        index="documents",
        body={
            "query": {
                "match": {
                    "text": query
                }
            },
            "size": top_k
        }
    )

    vector_texts = []
    for match in vector_results.matches:
        vector_texts.append(match.metadata["text"])

    keyword_texts = []
    for hit in keyword_results["hits"]["hits"]:
        keyword_texts.append(hit["_source"]["text"])

    all_results = list(set(vector_texts + keyword_texts))

    print(f"Vector results: {len(vector_texts)}")
    print(f"Keyword results: {len(keyword_texts)}")
    print(f"Combined: {len(all_results)}")

    return {
        "vector_results": vector_texts,
        "keyword_results": keyword_texts,
        "combined": all_results[:top_k]
    }