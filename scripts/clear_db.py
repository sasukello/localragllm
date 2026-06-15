#!/usr/bin/env python3
"""Clear all data from Neo4j database."""

import sys
import click
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logger import logger
from src.embeddings import Neo4jVectorStore


@click.command()
@click.option(
    "--confirm",
    is_flag=True,
    default=False,
    help="Skip confirmation prompt"
)
def clear_database(confirm: bool):
    """Clear all data from Neo4j database."""
    logger.warning("This will delete ALL data from the Neo4j database!")
    
    if not confirm:
        response = click.confirm("Are you sure you want to continue?", default=False)
        if not response:
            logger.info("Operation cancelled")
            return
            
    logger.info("Clearing database...")
    
    try:
        with Neo4jVectorStore() as store:
            # Get current statistics
            stats_before = store.get_statistics()
            logger.info(f"Current database statistics: {stats_before}")
            
            # Clear all data
            with store.driver.session(database=store.database) as session:
                # Delete all nodes and relationships
                result = session.run("""
                    MATCH (n)
                    DETACH DELETE n
                    RETURN count(n) as deleted_count
                """)
                
                record = result.single()
                deleted_count = record["deleted_count"] if record else 0
                
            # Get statistics after deletion
            stats_after = store.get_statistics()
            
            logger.info(f"Deleted {deleted_count} nodes")
            logger.info(f"Database statistics after clearing: {stats_after}")
            logger.info("Database cleared successfully")
            
    except Exception as e:
        logger.error(f"Failed to clear database: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    clear_database()
