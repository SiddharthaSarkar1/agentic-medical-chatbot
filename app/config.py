# Here we have created a centralized configuration management file
import os
import certifi
from dotenv import load_dotenv

# --- AUTOMATIC SSL FIX FOR CONDA/PYTHON ENVIRONMENTS ---
ssl_cert = os.environ.get('SSL_CERT_FILE')
if ssl_cert and not os.path.exists(ssl_cert):
    os.environ['SSL_CERT_FILE'] = certifi.where()
elif not ssl_cert:
    os.environ['SSL_CERT_FILE'] = certifi.where()
# --------------------------------------------------------

load_dotenv()

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    mistral_api_key: str = ""
    google_api_key: str = ""
    tavily_api_key: str = ""
    cohere_api_key: str = ""
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    ollama_base_url: str = ""
    pinecone_api_key: str = ""
    pinecone_index_name: str = "medical-agent-demo"
    api_token: str = ""
    allowed_origins: str = 'http://localhost:8000,http://127.0.0.1:8000,https://localhost:8000,https://127.0.0.1:8000'
    
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
