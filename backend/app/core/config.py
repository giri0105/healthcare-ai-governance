"""
Application configuration using Pydantic Settings
Loads environment variables and provides type-safe access
"""

from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "Healthcare AI Governance Platform"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Supabase
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    
    # Database
    DATABASE_URL: str
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    
    # IBM Watsonx.governance (for audit and AI decision governance)
    WATSONX_GOVERNANCE_API_KEY: str = ""
    WATSONX_GOVERNANCE_URL: str = "https://api.dataplatform.cloud.ibm.com"
    WATSONX_PROJECT_ID: str = ""
    WATSONX_SPACE_ID: str = ""
    USE_WATSONX_AUDIT: bool = True
    USE_WATSONX_DECISION_GOVERNANCE: bool = True
    
    # IBM Watsonx AI
    WATSONX_API_KEY: str = ""
    WATSONX_URL: str = "https://us-south.ml.cloud.ibm.com"
    
    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    
    # Google Gemini
    GEMINI_API_KEY: str = ""
    
    # Hugging Face
    HUGGINGFACE_API_KEY: str = ""
    HF_MODEL_NAME: str = "meta-llama/Llama-2-70b-chat-hf"
    
    # Vector Store
    VECTOR_STORE_PATH: str = "./data/vector_store"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Governance Thresholds
    BIAS_THRESHOLD: float = 0.15
    RISK_THRESHOLD: float = 0.70
    CONFIDENCE_THRESHOLD: float = 0.75
    FACTUALITY_THRESHOLD: float = 0.80
    
    # Multi-Agent
    MAX_AGENT_ITERATIONS: int = 5
    AGENT_TIMEOUT_SECONDS: int = 120
    
    # Human-in-the-Loop
    HITL_ENABLED: bool = True
    AUTO_APPROVE_THRESHOLD: float = 0.95
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60
    
    # Healthcare Specific
    HIPAA_COMPLIANCE_MODE: bool = True
    PHI_ENCRYPTION_ENABLED: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
