from functools import lru_cache
from pinecone import Pinecone, ServerlessSpec
# Use the new, recommended package for Ollama
from langchain_ollama import OllamaEmbeddings
from app.config import settings

@lru_cache()
def clients():
    if not settings.ollama_base_url or not settings.pinecone_api_key:
        raise ValueError("Ollama base URL and Pinecone API key must be set in the environment variables.")

    # Make sure you have an embedding model running on Ollama.
    # The model name is specified in your settings, defaulting to 'nomic-embed-text'
    ollama_embed = OllamaEmbeddings(
        model=getattr(settings, 'ollama_embed_model', 'nomic-embed-text'), 
        base_url=settings.ollama_base_url
    )
    return ollama_embed, Pinecone(api_key=settings.pinecone_api_key)

def ensure_index():
    _, pc = clients()

    # The dimension of the embeddings depends on the model you use.
    # For nomic-embed-text, the dimension is 768.
    # For other models, it might be different (e.g., 4096 for gemma).
    # Please adjust the dimension according to your embedding model.
    index_dimension = 768 # Example for nomic-embed-text

    if settings.pinecone_index_name not in pc.list_indexes().names():
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=index_dimension,
            metric='cosine',
            spec=ServerlessSpec(cloud='aws', region='us-east-1')
        )
    return pc.Index(settings.pinecone_index_name)

def embed(texts):
    ollama_embed, _ = clients()
    # Note: embed_documents now correctly handles batches of texts
    return ollama_embed.embed_documents(texts)

def search_kb(query, top_k=5):
    index = ensure_index()
    # embed_query is used for single queries
    vector = clients()[0].embed_query(query)
    result = index.query(vector=vector, top_k=top_k, include_metadata=True)
    return [{'page': m.metadata.get('page'), 'text': m.metadata.get('text',''), 'score': round(m.score,3), 'source': 'Gale Encyclopedia (2002)'} for m in result.matches if m.score >= 0.30]