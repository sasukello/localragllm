"""Configuration management using Pydantic."""

import os
from typing import List, Optional
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class OllamaConfig(BaseSettings):
    """Ollama configuration."""
    
    base_url: str = Field(default="http://localhost:11434", description="Ollama API base URL")
    model: str = Field(default="gpt-oss:20b", description="Model to use for generation")
    embedding_model: str = Field(default="nomic-embed-text", description="Model for embeddings")
    timeout: int = Field(default=300, description="Request timeout in seconds")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Generation temperature")
    max_tokens: int = Field(default=2048, ge=1, description="Maximum tokens to generate")
    
    model_config = SettingsConfigDict(env_prefix="OLLAMA_")


class Neo4jConfig(BaseSettings):
    """Neo4j database configuration."""
    
    uri: str = Field(default="bolt://localhost:7687", description="Neo4j connection URI")
    username: str = Field(default="neo4j", description="Neo4j username")
    password: str = Field(default="password123", description="Neo4j password")
    database: str = Field(default="neo4j", description="Neo4j database name")
    max_connection_lifetime: int = Field(default=3600, description="Max connection lifetime in seconds")
    max_connection_pool_size: int = Field(default=50, description="Max connection pool size")
    
    model_config = SettingsConfigDict(env_prefix="NEO4J_")


class RedisConfig(BaseSettings):
    """Redis cache configuration."""
    
    host: str = Field(default="localhost", description="Redis host")
    port: int = Field(default=6379, description="Redis port")
    db: int = Field(default=0, description="Redis database number")
    password: Optional[str] = Field(default=None, description="Redis password")
    cache_ttl: int = Field(default=3600, description="Cache TTL in seconds")
    
    model_config = SettingsConfigDict(env_prefix="REDIS_")
    
    @property
    def url(self) -> str:
        """Get Redis connection URL."""
        if self.password:
            return f"redis://:{self.password}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"


class PDFConfig(BaseSettings):
    """PDF processing configuration."""
    
    max_pdf_size_mb: int = Field(default=100, description="Maximum PDF size in MB")
    chunk_size: int = Field(default=1000, description="Text chunk size")
    chunk_overlap: int = Field(default=200, description="Chunk overlap size")
    extraction_method: str = Field(default="pdfplumber", description="PDF extraction method")
    
    model_config = SettingsConfigDict(env_prefix="PDF_")
    
    @field_validator("extraction_method")
    @classmethod
    def validate_extraction_method(cls, v: str) -> str:
        """Validate extraction method."""
        allowed_methods = ["pdfplumber", "pypdf"]
        if v not in allowed_methods:
            raise ValueError(f"Extraction method must be one of {allowed_methods}")
        return v


class EmbeddingConfig(BaseSettings):
    """Embedding configuration."""
    
    dimension: int = Field(default=768, description="Embedding dimension")
    batch_size: int = Field(default=32, description="Batch size for embedding generation")
    cache_enabled: bool = Field(default=True, description="Enable embedding cache")
    
    model_config = SettingsConfigDict(env_prefix="EMBEDDING_")


class RAGConfig(BaseSettings):
    """RAG configuration."""
    
    top_k_documents: int = Field(default=5, ge=1, description="Number of documents to retrieve")
    similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0, description="Similarity threshold")
    context_window: int = Field(default=4096, description="Context window size")
    max_context_length: int = Field(default=3000, description="Maximum context length")
    
    model_config = SettingsConfigDict(env_prefix="RAG_")


class APIConfig(BaseSettings):
    """API configuration."""
    
    host: str = Field(default="0.0.0.0", description="API host")
    port: int = Field(default=8000, description="API port")
    workers: int = Field(default=4, description="Number of workers")
    reload: bool = Field(default=True, description="Enable auto-reload")
    
    model_config = SettingsConfigDict(env_prefix="API_")


class SecurityConfig(BaseSettings):
    """Security configuration."""
    
    secret_key: str = Field(default="your-secret-key-here-change-in-production", description="Secret key")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="CORS allowed origins"
    )
    cors_allow_credentials: bool = Field(default=True, description="Allow credentials")
    cors_allow_methods: List[str] = Field(
        default=["GET", "POST", "PUT", "DELETE"],
        description="CORS allowed methods"
    )
    cors_allow_headers: List[str] = Field(default=["*"], description="CORS allowed headers")
    
    model_config = SettingsConfigDict(env_prefix="")


class StorageConfig(BaseSettings):
    """File storage configuration."""
    
    upload_dir: Path = Field(default=Path("./data/raw_pdfs"), description="Upload directory")
    processed_dir: Path = Field(default=Path("./data/processed"), description="Processed files directory")
    cache_dir: Path = Field(default=Path("./data/cache"), description="Cache directory")
    max_upload_size_mb: int = Field(default=100, description="Maximum upload size in MB")
    
    model_config = SettingsConfigDict(env_prefix="")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)


class LoggingConfig(BaseSettings):
    """Logging configuration."""
    
    level: str = Field(default="INFO", description="Log level")
    log_dir: Path = Field(default=Path("./logs"), description="Log directory")
    log_file_rotation: str = Field(default="10 MB", description="Log file rotation")
    log_file_retention: int = Field(default=10, description="Log file retention count")
    
    model_config = SettingsConfigDict(env_prefix="LOG_")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create log directory if it doesn't exist
        self.log_dir.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """Main application settings."""
    
    app_name: str = Field(default="Local_LLM_RAG", description="Application name")
    app_env: str = Field(default="development", description="Application environment")
    debug: bool = Field(default=True, description="Debug mode")
    
    # Sub-configurations
    ollama: OllamaConfig = Field(default_factory=OllamaConfig)
    neo4j: Neo4jConfig = Field(default_factory=Neo4jConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    pdf: PDFConfig = Field(default_factory=PDFConfig)
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    rag: RAGConfig = Field(default_factory=RAGConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow"  # Permitir campos extra del .env
    )


# Global settings instance
settings = Settings()
