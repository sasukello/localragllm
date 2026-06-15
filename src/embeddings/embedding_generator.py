"""Embedding generation using Ollama."""

import json
from typing import List, Optional, Union, Dict
import numpy as np
from tqdm import tqdm
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..core.config import settings
from ..core.logger import logger
from ..utils.cache import EmbeddingCache


class EmbeddingGenerator:
    """Generate embeddings using Ollama."""
    
    def __init__(
        self,
        model: Optional[str] = None,
        cache_enabled: Optional[bool] = None
    ):
        """
        Initialize embedding generator.
        
        Args:
            model: Embedding model to use
            cache_enabled: Whether to use cache
        """
        self.model = model or settings.ollama.embedding_model
        self.base_url = settings.ollama.base_url
        self.dimension = settings.embedding.dimension
        self.batch_size = settings.embedding.batch_size
        
        # Setup cache
        self.cache_enabled = (
            cache_enabled if cache_enabled is not None 
            else settings.embedding.cache_enabled
        )
        self.cache = EmbeddingCache() if self.cache_enabled else None
        
        # Setup session with retries
        self.session = self._setup_session()
        
        # Verify model availability
        self._verify_model()
        
    def _setup_session(self) -> requests.Session:
        """Setup requests session with retries."""
        session = requests.Session()
        retry = Retry(
            total=3,
            read=3,
            connect=3,
            backoff_factor=0.3,
            status_forcelist=(500, 502, 504)
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        return session
        
    def _verify_model(self):
        """Verify that the embedding model is available in Ollama."""
        try:
            response = self.session.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]
            
            if self.model not in model_names:
                logger.warning(
                    f"Embedding model '{self.model}' not found in Ollama. "
                    f"Available models: {model_names}"
                )
                logger.info(f"Attempting to pull model '{self.model}'...")
                self._pull_model()
                
        except Exception as e:
            logger.error(f"Error verifying Ollama model: {str(e)}")
            raise
            
    def _pull_model(self):
        """Pull the embedding model from Ollama."""
        try:
            response = self.session.post(
                f"{self.base_url}/api/pull",
                json={"name": self.model},
                timeout=settings.ollama.timeout
            )
            response.raise_for_status()
            logger.info(f"Successfully pulled model '{self.model}'")
        except Exception as e:
            logger.error(f"Error pulling model '{self.model}': {str(e)}")
            raise
            
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        if not text:
            raise ValueError("Text cannot be empty")
            
        # Check cache
        if self.cache_enabled and self.cache:
            cached_embedding = self.cache.get(text)
            if cached_embedding is not None:
                return cached_embedding
                
        try:
            response = self.session.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model,
                    "prompt": text
                },
                timeout=settings.ollama.timeout
            )
            response.raise_for_status()
            
            embedding = response.json()["embedding"]
            
            # Cache the result
            if self.cache_enabled and self.cache:
                self.cache.set(text, embedding)
                
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise
            
    def generate_embeddings(
        self,
        texts: List[str],
        show_progress: bool = True
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            show_progress: Whether to show progress bar
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        # Create progress bar if needed
        iterator = tqdm(texts, desc="Generating embeddings") if show_progress else texts
        
        for text in iterator:
            try:
                embedding = self.generate_embedding(text)
                embeddings.append(embedding)
            except Exception as e:
                logger.error(f"Error generating embedding for text: {str(e)}")
                # Append zero vector as fallback
                embeddings.append([0.0] * self.dimension)
                
        return embeddings
        
    def embed_documents(
        self,
        documents: List[Dict],
        text_field: str = "content",
        show_progress: bool = True
    ) -> List[Dict]:
        """
        Generate embeddings for documents.
        
        Args:
            documents: List of documents
            text_field: Field containing text to embed
            show_progress: Whether to show progress bar
            
        Returns:
            Documents with added embedding field
        """
        # Extract texts
        texts = [doc.get(text_field, "") for doc in documents]
        
        # Generate embeddings
        embeddings = self.generate_embeddings(texts, show_progress)
        
        # Add embeddings to documents
        for doc, embedding in zip(documents, embeddings):
            doc["embedding"] = embedding
            
        return documents
        
    def calculate_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float]
    ) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Cosine similarity score
        """
        # Convert to numpy arrays
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        # Calculate cosine similarity
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        similarity = dot_product / (norm1 * norm2)
        return float(similarity)
        
    def find_similar(
        self,
        query_embedding: List[float],
        embeddings: List[List[float]],
        top_k: int = 5,
        threshold: Optional[float] = None
    ) -> List[tuple[int, float]]:
        """
        Find similar embeddings to a query.
        
        Args:
            query_embedding: Query embedding vector
            embeddings: List of embeddings to search
            top_k: Number of top results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of (index, similarity_score) tuples
        """
        similarities = []
        
        for i, embedding in enumerate(embeddings):
            similarity = self.calculate_similarity(query_embedding, embedding)
            
            if threshold is None or similarity >= threshold:
                similarities.append((i, similarity))
                
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top k
        return similarities[:top_k]
