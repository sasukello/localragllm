"""RAG Engine - Main orchestrator for retrieval-augmented generation."""

from typing import Dict, List, Optional, Tuple, Generator
import time

from ..core.config import settings
from ..core.logger import logger
from ..embeddings import EmbeddingGenerator, Neo4jVectorStore
from .ollama_client import OllamaClient


class RAGEngine:
    """Main RAG engine for query processing."""
    
    def __init__(
        self,
        embedding_generator: Optional[EmbeddingGenerator] = None,
        vector_store: Optional[Neo4jVectorStore] = None,
        llm_client: Optional[OllamaClient] = None
    ):
        """
        Initialize RAG engine.
        
        Args:
            embedding_generator: Embedding generator instance
            vector_store: Vector store instance
            llm_client: LLM client instance
        """
        self.embedding_generator = embedding_generator or EmbeddingGenerator()
        self.vector_store = vector_store or Neo4jVectorStore()
        self.llm_client = llm_client or OllamaClient()
        
        # RAG configuration
        self.top_k = settings.rag.top_k_documents
        self.similarity_threshold = settings.rag.similarity_threshold
        self.max_context_length = settings.rag.max_context_length
        
    def query(
        self,
        question: str,
        top_k: Optional[int] = None,
        threshold: Optional[float] = None,
        system_prompt: Optional[str] = None,
        stream: bool = False,
        include_sources: bool = True,
        **generation_kwargs
    ) -> Dict | Generator:
        """
        Process a query using RAG.
        
        Args:
            question: User question
            top_k: Number of documents to retrieve
            threshold: Similarity threshold
            system_prompt: System prompt for generation
            stream: Whether to stream the response
            include_sources: Whether to include source documents
            **generation_kwargs: Additional generation parameters
            
        Returns:
            Response dictionary or generator for streaming
        """
        start_time = time.time()
        
        # Use provided parameters or defaults
        top_k = top_k or self.top_k
        threshold = threshold or self.similarity_threshold
        
        try:
            # Step 1: Generate embedding for the question
            logger.info(f"Processing query: {question[:100]}...")
            query_embedding = self.embedding_generator.generate_embedding(question)
            
            # Step 2: Retrieve relevant documents
            retrieved_docs = self.vector_store.search_similar(
                query_embedding,
                top_k=top_k,
                threshold=threshold
            )
            
            if not retrieved_docs:
                logger.warning("No relevant documents found")
                return self._generate_no_context_response(question, stream)
                
            logger.info(f"Retrieved {len(retrieved_docs)} relevant documents")
            
            # Step 3: Build context from retrieved documents
            context = self._build_context(retrieved_docs)
            
            # Step 4: Generate response
            if stream:
                return self._stream_response(
                    question,
                    context,
                    retrieved_docs if include_sources else None,
                    system_prompt,
                    start_time,
                    **generation_kwargs
                )
            else:
                response = self._generate_response(
                    question,
                    context,
                    system_prompt,
                    **generation_kwargs
                )
                
                # Prepare final result
                result = {
                    "question": question,
                    "answer": response,
                    "processing_time": time.time() - start_time,
                    "documents_retrieved": len(retrieved_docs)
                }
                
                if include_sources:
                    result["sources"] = [
                        {
                            "chunk_id": doc["chunk_id"],
                            "document_id": doc["document_id"],
                            "filename": doc["filename"],
                            "chunk_index": doc["chunk_index"],
                            "score": doc["score"],
                            "content_preview": doc["content"][:200] + "..."
                        }
                        for doc in retrieved_docs
                    ]
                    
                return result
                
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            raise
            
    def _build_context(self, documents: List[Dict]) -> str:
        """
        Build context from retrieved documents.
        
        Args:
            documents: Retrieved documents
            
        Returns:
            Context string
        """
        context_parts = []
        total_length = 0
        
        for i, doc in enumerate(documents):
            # Format document reference
            doc_ref = f"[Document {i+1}: {doc['filename']} (chunk {doc['chunk_index']+1}/{doc['total_chunks']})]"
            content = doc["content"]
            
            # Check if adding this would exceed max context
            part_length = len(doc_ref) + len(content) + 2  # +2 for newlines
            if total_length + part_length > self.max_context_length:
                logger.warning(f"Context truncated at document {i+1}")
                break
                
            context_parts.append(f"{doc_ref}\n{content}")
            total_length += part_length
            
        return "\n\n".join(context_parts)
        
    def _generate_response(
        self,
        question: str,
        context: str,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Generate response using LLM.
        
        Args:
            question: User question
            context: Retrieved context
            system_prompt: System prompt
            **kwargs: Generation parameters
            
        Returns:
            Generated response
        """
        # Format prompt
        prompt = self.llm_client.format_prompt(question, context, system_prompt)
        
        # Generate response
        response = self.llm_client.generate(prompt, **kwargs)
        
        return response
        
    def _stream_response(
        self,
        question: str,
        context: str,
        sources: Optional[List[Dict]],
        system_prompt: Optional[str],
        start_time: float,
        **kwargs
    ) -> Generator:
        """
        Stream response with metadata.
        
        Args:
            question: User question
            context: Retrieved context
            sources: Source documents
            system_prompt: System prompt
            start_time: Query start time
            **kwargs: Generation parameters
            
        Yields:
            Response chunks
        """
        # First yield metadata
        metadata = {
            "type": "metadata",
            "question": question,
            "documents_retrieved": len(sources) if sources else 0,
            "sources": sources
        }
        yield metadata
        
        # Format prompt
        prompt = self.llm_client.format_prompt(question, context, system_prompt)
        
        # Stream response
        for chunk in self.llm_client.generate(prompt, stream=True, **kwargs):
            yield {
                "type": "content",
                "content": chunk
            }
            
        # Final metadata
        yield {
            "type": "done",
            "processing_time": time.time() - start_time
        }
        
    def _generate_no_context_response(
        self,
        question: str,
        stream: bool = False
    ) -> Dict | Generator:
        """
        Generate response when no context is found.
        
        Args:
            question: User question
            stream: Whether to stream
            
        Returns:
            Response
        """
        no_context_response = (
            "I couldn't find any relevant information in the knowledge base "
            "to answer your question. The question might be outside the scope "
            "of the available documents, or the documents might not contain "
            "information about this topic."
        )
        
        if stream:
            def stream_generator():
                yield {
                    "type": "metadata",
                    "question": question,
                    "documents_retrieved": 0,
                    "sources": []
                }
                yield {
                    "type": "content",
                    "content": no_context_response
                }
                yield {
                    "type": "done",
                    "processing_time": 0
                }
            return stream_generator()
        else:
            return {
                "question": question,
                "answer": no_context_response,
                "processing_time": 0,
                "documents_retrieved": 0,
                "sources": []
            }
            
    def add_documents(
        self,
        documents: List[Dict],
        show_progress: bool = True
    ) -> Dict[str, int]:
        """
        Add documents to the knowledge base.
        
        Args:
            documents: List of documents with chunks
            show_progress: Whether to show progress
            
        Returns:
            Statistics dictionary
        """
        stats = {
            "documents_added": 0,
            "chunks_added": 0,
            "errors": 0
        }
        
        for doc in documents:
            try:
                # Store document
                doc_id = self.vector_store.store_document(doc)
                
                # Get chunks for this document
                chunks = doc.get("chunks", [])
                
                # Generate embeddings for chunks if not present
                if chunks and "embedding" not in chunks[0]:
                    chunks = self.embedding_generator.embed_documents(
                        chunks,
                        show_progress=show_progress
                    )
                    
                # Store chunks
                chunk_ids = self.vector_store.store_chunks(chunks, doc_id)
                
                stats["documents_added"] += 1
                stats["chunks_added"] += len(chunk_ids)
                
            except Exception as e:
                logger.error(f"Error adding document {doc.get('filename', 'unknown')}: {str(e)}")
                stats["errors"] += 1
                
        return stats
        
    def get_statistics(self) -> Dict:
        """
        Get system statistics.
        
        Returns:
            Statistics dictionary
        """
        # Get vector store stats
        db_stats = self.vector_store.get_statistics()
        
        # Get model info
        model_info = self.llm_client.get_model_info()
        
        return {
            "database": db_stats,
            "model": {
                "name": self.llm_client.model,
                "info": model_info
            },
            "configuration": {
                "top_k": self.top_k,
                "similarity_threshold": self.similarity_threshold,
                "max_context_length": self.max_context_length,
                "embedding_dimension": self.embedding_generator.dimension
            }
        }




