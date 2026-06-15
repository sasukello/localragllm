"""Caching utilities for embeddings."""

import json
import hashlib
from typing import List, Optional, Any, Dict
import redis
from redis.exceptions import RedisError

from ..core.config import settings
from ..core.logger import logger


class EmbeddingCache:
    """Cache for storing and retrieving embeddings."""
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        db: Optional[int] = None,
        password: Optional[str] = None,
        ttl: Optional[int] = None,
        prefix: str = "embedding:"
    ):
        """
        Initialize embedding cache.
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Redis password
            ttl: Time to live for cache entries
            prefix: Key prefix for cache entries
        """
        self.host = host or settings.redis.host
        self.port = port or settings.redis.port
        self.db = db or settings.redis.db
        self.password = password or settings.redis.password
        self.ttl = ttl or settings.redis.cache_ttl
        self.prefix = prefix
        
        # Initialize Redis client
        self.client = self._create_client()
        
    def _create_client(self) -> redis.Redis:
        """Create Redis client."""
        try:
            client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=False  # We'll handle encoding/decoding
            )
            # Test connection
            client.ping()
            logger.info("Successfully connected to Redis cache")
            return client
        except RedisError as e:
            logger.warning(f"Failed to connect to Redis cache: {str(e)}")
            # Return a dummy client that always returns None
            return DummyRedisClient()
            
    def _generate_key(self, text: str) -> str:
        """
        Generate cache key from text.
        
        Args:
            text: Text to generate key from
            
        Returns:
            Cache key
        """
        # Create hash of text for consistent key
        text_hash = hashlib.sha256(text.encode()).hexdigest()
        return f"{self.prefix}{text_hash}"
        
    def get(self, text: str) -> Optional[List[float]]:
        """
        Get embedding from cache.
        
        Args:
            text: Text to get embedding for
            
        Returns:
            Embedding vector or None if not found
        """
        try:
            key = self._generate_key(text)
            value = self.client.get(key)
            
            if value:
                # Decode JSON
                embedding = json.loads(value)
                logger.debug(f"Cache hit for text hash: {key}")
                return embedding
                
            logger.debug(f"Cache miss for text hash: {key}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting from cache: {str(e)}")
            return None
            
    def set(self, text: str, embedding: List[float]) -> bool:
        """
        Set embedding in cache.
        
        Args:
            text: Text to cache embedding for
            embedding: Embedding vector
            
        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._generate_key(text)
            # Encode as JSON
            value = json.dumps(embedding)
            
            # Set with TTL
            self.client.setex(key, self.ttl, value)
            logger.debug(f"Cached embedding for text hash: {key}")
            return True
            
        except Exception as e:
            logger.error(f"Error setting cache: {str(e)}")
            return False
            
    def delete(self, text: str) -> bool:
        """
        Delete embedding from cache.
        
        Args:
            text: Text to delete embedding for
            
        Returns:
            True if deleted, False otherwise
        """
        try:
            key = self._generate_key(text)
            result = self.client.delete(key)
            logger.debug(f"Deleted cache entry: {key}")
            return bool(result)
            
        except Exception as e:
            logger.error(f"Error deleting from cache: {str(e)}")
            return False
            
    def clear(self) -> bool:
        """
        Clear all embeddings from cache.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Find all keys with prefix
            pattern = f"{self.prefix}*"
            keys = list(self.client.scan_iter(match=pattern))
            
            if keys:
                self.client.delete(*keys)
                logger.info(f"Cleared {len(keys)} entries from cache")
            else:
                logger.info("No cache entries to clear")
                
            return True
            
        except Exception as e:
            logger.error(f"Error clearing cache: {str(e)}")
            return False
            
    def stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Statistics dictionary
        """
        try:
            # Count keys with prefix
            pattern = f"{self.prefix}*"
            keys = list(self.client.scan_iter(match=pattern))
            
            # Get memory usage
            info = self.client.info("memory")
            
            return {
                "entries": len(keys),
                "memory_used_human": info.get("used_memory_human", "N/A"),
                "memory_used_bytes": info.get("used_memory", 0),
                "connected": True
            }
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {
                "entries": 0,
                "memory_used_human": "N/A",
                "memory_used_bytes": 0,
                "connected": False
            }


class DummyRedisClient:
    """Dummy Redis client for when Redis is not available."""
    
    def __init__(self):
        """Initialize dummy client."""
        logger.warning("Using dummy Redis client - caching disabled")
        
    def get(self, key: str) -> None:
        """Always return None."""
        return None
        
    def setex(self, key: str, ttl: int, value: str) -> bool:
        """Always return True."""
        return True
        
    def delete(self, *keys) -> int:
        """Always return 0."""
        return 0
        
    def scan_iter(self, match: str = None) -> List:
        """Always return empty list."""
        return []
        
    def info(self, section: str = None) -> Dict:
        """Return empty info."""
        return {}
        
    def ping(self) -> bool:
        """Always return False."""
        return False
