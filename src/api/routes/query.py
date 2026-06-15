"""Query endpoints for RAG."""

import json
from typing import Optional, List, Dict, Any

from fastapi import APIRouter, HTTPException, Query as QueryParam
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ...core.logger import logger
from ...rag import RAGEngine


router = APIRouter()


class QueryRequest(BaseModel):
    """Query request model."""
    question: str = Field(..., description="Question to ask")
    top_k: Optional[int] = Field(None, ge=1, le=20, description="Number of documents to retrieve")
    threshold: Optional[float] = Field(None, ge=0.0, le=1.0, description="Similarity threshold")
    system_prompt: Optional[str] = Field(None, description="Custom system prompt")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0, description="Generation temperature")
    max_tokens: Optional[int] = Field(None, ge=1, le=4096, description="Maximum tokens to generate")
    stream: bool = Field(False, description="Stream the response")
    include_sources: bool = Field(True, description="Include source documents")


class QueryResponse(BaseModel):
    """Query response model."""
    question: str
    answer: str
    processing_time: float
    documents_retrieved: int
    sources: Optional[List[Dict[str, Any]]] = None


class SearchRequest(BaseModel):
    """Search request model."""
    query: str = Field(..., description="Search query")
    top_k: Optional[int] = Field(5, ge=1, le=20, description="Number of results")
    threshold: Optional[float] = Field(0.7, ge=0.0, le=1.0, description="Similarity threshold")


class SearchResult(BaseModel):
    """Search result model."""
    chunk_id: str
    document_id: str
    filename: str
    content: str
    score: float
    chunk_index: int
    total_chunks: int


@router.post("/", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Process a query using RAG.
    
    Args:
        request: Query request
        
    Returns:
        Query response with answer and sources
    """
    try:
        # Initialize RAG engine
        rag_engine = RAGEngine()
        
        # Process query
        if request.stream:
            # Return streaming response
            return StreamingResponse(
                stream_query(rag_engine, request),
                media_type="text/event-stream"
            )
        else:
            # Regular response
            result = rag_engine.query(
                question=request.question,
                top_k=request.top_k,
                threshold=request.threshold,
                system_prompt=request.system_prompt,
                include_sources=request.include_sources,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            return QueryResponse(**result)
            
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


async def stream_query(rag_engine: RAGEngine, request: QueryRequest):
    """
    Stream query response.
    
    Args:
        rag_engine: RAG engine instance
        request: Query request
        
    Yields:
        Server-sent events
    """
    try:
        # Get response generator
        generator = rag_engine.query(
            question=request.question,
            top_k=request.top_k,
            threshold=request.threshold,
            system_prompt=request.system_prompt,
            stream=True,
            include_sources=request.include_sources,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        # Stream events
        for chunk in generator:
            # Format as server-sent event
            if chunk["type"] == "metadata":
                event = {
                    "event": "metadata",
                    "data": {
                        "question": chunk["question"],
                        "documents_retrieved": chunk["documents_retrieved"],
                        "sources": chunk.get("sources", [])
                    }
                }
            elif chunk["type"] == "content":
                event = {
                    "event": "content",
                    "data": chunk["content"]
                }
            elif chunk["type"] == "done":
                event = {
                    "event": "done",
                    "data": {
                        "processing_time": chunk["processing_time"]
                    }
                }
            else:
                continue
                
            # Send event
            yield f"event: {event['event']}\n"
            yield f"data: {json.dumps(event['data'])}\n\n"
            
    except Exception as e:
        logger.error(f"Error in stream: {str(e)}")
        error_event = {
            "event": "error",
            "data": {"error": str(e)}
        }
        yield f"event: error\n"
        yield f"data: {json.dumps(error_event['data'])}\n\n"


@router.post("/search", response_model=List[SearchResult])
async def search(request: SearchRequest):
    """
    Search for relevant documents without generating an answer.
    
    Args:
        request: Search request
        
    Returns:
        List of relevant chunks
    """
    try:
        # Initialize components
        from ...embeddings import EmbeddingGenerator, Neo4jVectorStore
        
        embedding_generator = EmbeddingGenerator()
        
        # Generate embedding for query
        query_embedding = embedding_generator.generate_embedding(request.query)
        
        # Search in vector store
        with Neo4jVectorStore() as store:
            results = store.search_similar(
                query_embedding,
                top_k=request.top_k,
                threshold=request.threshold
            )
            
        # Format results
        search_results = []
        for result in results:
            search_results.append(SearchResult(
                chunk_id=result["chunk_id"],
                document_id=result["document_id"],
                filename=result["filename"],
                content=result["content"],
                score=result["score"],
                chunk_index=result["chunk_index"],
                total_chunks=result["total_chunks"]
            ))
            
        return search_results
        
    except Exception as e:
        logger.error(f"Error searching: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error searching: {str(e)}"
        )


@router.get("/models")
async def list_models():
    """
    List available LLM models.
    
    Returns:
        List of model names
    """
    try:
        from ...rag import OllamaClient
        
        client = OllamaClient()
        models = client.list_models()
        
        return {
            "models": models,
            "current_model": client.model
        }
        
    except Exception as e:
        logger.error(f"Error listing models: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error listing models: {str(e)}"
        )


