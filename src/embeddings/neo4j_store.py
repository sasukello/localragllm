"""Neo4j vector store for embeddings."""

from typing import Dict, List, Optional, Tuple, Any
import json
from datetime import datetime

from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
import numpy as np

from ..core.config import settings
from ..core.logger import logger


class Neo4jVectorStore:
    """Store and retrieve embeddings using Neo4j."""
    
    def __init__(
        self,
        uri: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        database: Optional[str] = None
    ):
        """
        Initialize Neo4j vector store.
        
        Args:
            uri: Neo4j connection URI
            username: Neo4j username
            password: Neo4j password
            database: Neo4j database name
        """
        self.uri = uri or settings.neo4j.uri
        self.username = username or settings.neo4j.username
        self.password = password or settings.neo4j.password
        self.database = database or settings.neo4j.database
        
        # Initialize driver
        self.driver = self._create_driver()
        
        # Create constraints and indexes
        self._initialize_database()
        
    def _create_driver(self):
        """Create Neo4j driver."""
        try:
            driver = GraphDatabase.driver(
                self.uri,
                auth=(self.username, self.password),
                max_connection_lifetime=settings.neo4j.max_connection_lifetime,
                max_connection_pool_size=settings.neo4j.max_connection_pool_size
            )
            # Verify connectivity
            driver.verify_connectivity()
            logger.info("Successfully connected to Neo4j")
            return driver
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {str(e)}")
            raise
            
    def _initialize_database(self):
        """Initialize database with constraints and indexes."""
        with self.driver.session(database=self.database) as session:
            try:
                # Create constraint for document nodes
                session.run("""
                    CREATE CONSTRAINT document_id_unique IF NOT EXISTS
                    FOR (d:Document) REQUIRE d.id IS UNIQUE
                """)
                
                # Create constraint for chunk nodes
                session.run("""
                    CREATE CONSTRAINT chunk_id_unique IF NOT EXISTS
                    FOR (c:Chunk) REQUIRE c.id IS UNIQUE
                """)
                
                # Create vector index for similarity search
                session.run("""
                    CREATE VECTOR INDEX chunk_embedding IF NOT EXISTS
                    FOR (c:Chunk) ON (c.embedding)
                    OPTIONS {indexConfig: {
                        `vector.dimensions`: $dimension,
                        `vector.similarity_function`: 'cosine'
                    }}
                """, dimension=settings.embedding.dimension)
                
                logger.info("Database initialization completed")
                
            except Neo4jError as e:
                logger.warning(f"Database initialization warning: {str(e)}")
                
    def close(self):
        """Close the Neo4j driver."""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j connection closed")
            
    def __enter__(self):
        """Context manager entry."""
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        
    def store_document(self, document: Dict) -> str:
        """
        Store a document in Neo4j.
        
        Args:
            document: Document data
            
        Returns:
            Document ID
        """
        with self.driver.session(database=self.database) as session:
            result = session.execute_write(self._create_document, document)
            return result
            
    def _create_document(self, tx, document: Dict) -> str:
        """Transaction function to create a document node."""
        query = """
            MERGE (d:Document {id: $id})
            SET d.filename = $filename,
                d.path = $path,
                d.hash = $hash,
                d.file_size_mb = $file_size_mb,
                d.extraction_method = $extraction_method,
                d.created_at = datetime(),
                d.metadata = $metadata
            RETURN d.id as id
        """
        
        result = tx.run(
            query,
            id=document["id"],
            filename=document["filename"],
            path=document["path"],
            hash=document["hash"],
            file_size_mb=document["file_size_mb"],
            extraction_method=document["extraction_method"],
            metadata=json.dumps(document.get("metadata", {}))
        )
        
        return result.single()["id"]
        
    def store_chunks(self, chunks: List[Dict], document_id: str) -> List[str]:
        """
        Store multiple chunks with embeddings.
        
        Args:
            chunks: List of chunks with embeddings
            document_id: Parent document ID
            
        Returns:
            List of chunk IDs
        """
        with self.driver.session(database=self.database) as session:
            chunk_ids = []
            
            for chunk in chunks:
                chunk_id = session.execute_write(
                    self._create_chunk,
                    chunk,
                    document_id
                )
                chunk_ids.append(chunk_id)
                
            logger.info(f"Stored {len(chunk_ids)} chunks for document {document_id}")
            return chunk_ids
            
    def _create_chunk(self, tx, chunk: Dict, document_id: str) -> str:
        """Transaction function to create a chunk node with embedding."""
        # Ensure embedding is a list of floats
        embedding = chunk.get("embedding", [])
        if isinstance(embedding, np.ndarray):
            embedding = embedding.tolist()
            
        query = """
            MATCH (d:Document {id: $document_id})
            CREATE (c:Chunk {
                id: $id,
                content: $content,
                chunk_index: $chunk_index,
                total_chunks: $total_chunks,
                chunk_size: $chunk_size,
                embedding: $embedding,
                created_at: datetime()
            })
            CREATE (d)-[:HAS_CHUNK]->(c)
            RETURN c.id as id
        """
        
        result = tx.run(
            query,
            document_id=document_id,
            id=chunk["id"],
            content=chunk["content"],
            chunk_index=chunk["chunk_index"],
            total_chunks=chunk["total_chunks"],
            chunk_size=chunk["chunk_size"],
            embedding=embedding
        )
        
        return result.single()["id"]
        
    def search_similar(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        threshold: float = 0.7
    ) -> List[Dict]:
        """
        Search for similar chunks using vector similarity.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of similar chunks with scores
        """
        # Ensure embedding is a list of floats
        if isinstance(query_embedding, np.ndarray):
            query_embedding = query_embedding.tolist()
            
        with self.driver.session(database=self.database) as session:
            results = session.execute_read(
                self._vector_search,
                query_embedding,
                top_k,
                threshold
            )
            return results
            
    def _vector_search(self, tx, query_embedding: List[float], top_k: int, threshold: float) -> List[Dict]:
        """Transaction function for vector similarity search."""
        query = """
            CALL db.index.vector.queryNodes(
                'chunk_embedding',
                $top_k,
                $query_embedding
            ) YIELD node as chunk, score
            WHERE score >= $threshold
            MATCH (d:Document)-[:HAS_CHUNK]->(chunk)
            RETURN chunk.id as chunk_id,
                   chunk.content as content,
                   chunk.chunk_index as chunk_index,
                   chunk.total_chunks as total_chunks,
                   d.id as document_id,
                   d.filename as filename,
                   d.path as path,
                   score
            ORDER BY score DESC
            LIMIT $top_k
        """
        
        result = tx.run(
            query,
            query_embedding=query_embedding,
            top_k=top_k,
            threshold=threshold
        )
        
        return [dict(record) for record in result]
        
    def get_document(self, document_id: str) -> Optional[Dict]:
        """
        Get a document by ID.
        
        Args:
            document_id: Document ID
            
        Returns:
            Document data or None
        """
        with self.driver.session(database=self.database) as session:
            result = session.execute_read(self._get_document, document_id)
            return result
            
    def _get_document(self, tx, document_id: str) -> Optional[Dict]:
        """Transaction function to get a document."""
        query = """
            MATCH (d:Document {id: $id})
            RETURN d.id as id,
                   d.filename as filename,
                   d.path as path,
                   d.hash as hash,
                   d.file_size_mb as file_size_mb,
                   d.extraction_method as extraction_method,
                   d.created_at as created_at,
                   d.metadata as metadata
        """
        
        result = tx.run(query, id=document_id)
        record = result.single()
        
        if record:
            data = dict(record)
            # Parse metadata JSON
            if data.get("metadata"):
                data["metadata"] = json.loads(data["metadata"])
            return data
            
        return None
        
    def get_document_chunks(self, document_id: str) -> List[Dict]:
        """
        Get all chunks for a document.
        
        Args:
            document_id: Document ID
            
        Returns:
            List of chunks
        """
        with self.driver.session(database=self.database) as session:
            results = session.execute_read(self._get_document_chunks, document_id)
            return results
            
    def _get_document_chunks(self, tx, document_id: str) -> List[Dict]:
        """Transaction function to get document chunks."""
        query = """
            MATCH (d:Document {id: $id})-[:HAS_CHUNK]->(c:Chunk)
            RETURN c.id as id,
                   c.content as content,
                   c.chunk_index as chunk_index,
                   c.total_chunks as total_chunks,
                   c.chunk_size as chunk_size
            ORDER BY c.chunk_index
        """
        
        result = tx.run(query, id=document_id)
        return [dict(record) for record in result]
        
    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document and all its chunks.
        
        Args:
            document_id: Document ID
            
        Returns:
            True if deleted, False otherwise
        """
        with self.driver.session(database=self.database) as session:
            result = session.execute_write(self._delete_document, document_id)
            return result
            
    def _delete_document(self, tx, document_id: str) -> bool:
        """Transaction function to delete a document."""
        query = """
            MATCH (d:Document {id: $id})
            OPTIONAL MATCH (d)-[:HAS_CHUNK]->(c:Chunk)
            DETACH DELETE d, c
            RETURN count(d) as deleted_count
        """
        
        result = tx.run(query, id=document_id)
        record = result.single()
        
        return record["deleted_count"] > 0
        
    def get_statistics(self) -> Dict:
        """
        Get database statistics.
        
        Returns:
            Statistics dictionary
        """
        with self.driver.session(database=self.database) as session:
            stats = session.execute_read(self._get_statistics)
            return stats
            
    def _get_statistics(self, tx) -> Dict:
        """Transaction function to get statistics."""
        query = """
            MATCH (d:Document)
            WITH count(d) as document_count
            MATCH (c:Chunk)
            WITH document_count, count(c) as chunk_count
            RETURN document_count, chunk_count
        """
        
        result = tx.run(query)
        record = result.single()
        
        if record:
            return dict(record)
        return {"document_count": 0, "chunk_count": 0}




