"""Health check endpoints."""

from fastapi import APIRouter, status
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from ...core.logger import logger
from ...embeddings import Neo4jVectorStore
from ...rag import OllamaClient


router = APIRouter()


@router.get("/")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "service": "Local LLM RAG API"
    }


@router.get("/ready")
async def readiness_check():
    """Readiness check with dependency verification."""
    checks = {
        "neo4j": False,
        "ollama": False
    }
    
    # Check Neo4j
    try:
        with Neo4jVectorStore() as store:
            stats = store.get_statistics()
            checks["neo4j"] = True
    except Exception as e:
        logger.error(f"Neo4j health check failed: {str(e)}")
        
    # Check Ollama
    try:
        client = OllamaClient()
        models = client.list_models()
        checks["ollama"] = len(models) > 0
    except Exception as e:
        logger.error(f"Ollama health check failed: {str(e)}")
        
    # Overall status
    all_healthy = all(checks.values())
    
    return {
        "status": "ready" if all_healthy else "not ready",
        "checks": checks
    }


@router.get("/live")
async def liveness_check():
    """Liveness check."""
    return {"status": "alive"}


@router.get("/metrics", response_class=Response)
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )











