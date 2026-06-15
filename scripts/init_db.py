#!/usr/bin/env python3
"""Initialize Neo4j database."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.config import settings
from src.core.logger import logger
from src.embeddings import Neo4jVectorStore


def init_database():
    """Initialize Neo4j database with required schema."""
    logger.info("Initializing Neo4j database...")
    
    try:
        # Create vector store (this will initialize the database)
        with Neo4jVectorStore() as store:
            # Get initial statistics
            stats = store.get_statistics()
            logger.info(f"Database initialized successfully")
            logger.info(f"Current statistics: {stats}")
            
        logger.info("Database initialization completed")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        return False


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
