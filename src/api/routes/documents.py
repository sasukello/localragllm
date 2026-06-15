"""Document management endpoints."""

import os
import shutil
from typing import List, Optional
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Query
from pydantic import BaseModel, Field

from ...core.config import settings
from ...core.logger import logger
from ...ingestion import PDFProcessor, TextSplitter
from ...embeddings import EmbeddingGenerator, Neo4jVectorStore
from ...rag import RAGEngine


router = APIRouter()


class DocumentResponse(BaseModel):
    """Document response model."""
    id: str
    filename: str
    path: str
    hash: str
    file_size_mb: float
    pages: int
    chunks: int
    created_at: Optional[str] = None


class DocumentListResponse(BaseModel):
    """Document list response model."""
    documents: List[DocumentResponse]
    total: int


class ProcessingStatus(BaseModel):
    """Processing status model."""
    status: str
    message: str
    document_id: Optional[str] = None


class DocumentStats(BaseModel):
    """Document statistics model."""
    total_documents: int
    total_chunks: int
    total_size_mb: float


def process_pdf_background(
    file_path: Path,
    filename: str,
    rag_engine: RAGEngine
):
    """
    Background task to process PDF.
    
    Args:
        file_path: Path to PDF file
        filename: Original filename
        rag_engine: RAG engine instance
    """
    try:
        # Process PDF
        processor = PDFProcessor()
        pdf_data = processor.process_pdf(file_path)
        
        # Split text into chunks
        splitter = TextSplitter()
        chunks = splitter.split_text(
            pdf_data["text"],
            metadata={
                "filename": filename,
                "pages": pdf_data["metadata"]["pages"]
            }
        )
        
        # Add chunks to document data
        pdf_data["chunks"] = chunks
        
        # Add to RAG engine
        stats = rag_engine.add_documents([pdf_data])
        
        logger.info(
            f"Successfully processed {filename}: "
            f"{stats['chunks_added']} chunks added"
        )
        
    except Exception as e:
        logger.error(f"Error processing {filename}: {str(e)}")
        # Clean up file on error
        if file_path.exists():
            file_path.unlink()
        raise


@router.post("/upload", response_model=ProcessingStatus)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload a PDF document for processing.
    
    Args:
        file: PDF file to upload
        background_tasks: FastAPI background tasks
        
    Returns:
        Processing status
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )
        
    # Check file size
    file_size_mb = 0
    try:
        # Save uploaded file
        upload_path = settings.storage.upload_dir / file.filename
        
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        file_size_mb = upload_path.stat().st_size / (1024 * 1024)
        
        if file_size_mb > settings.storage.max_upload_size_mb:
            upload_path.unlink()
            raise HTTPException(
                status_code=400,
                detail=f"File too large: {file_size_mb:.2f} MB (max: {settings.storage.max_upload_size_mb} MB)"
            )
            
    except Exception as e:
        logger.error(f"Error saving uploaded file: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Error saving uploaded file"
        )
        
    # Initialize RAG engine
    rag_engine = RAGEngine()
    
    # Process in background
    background_tasks.add_task(
        process_pdf_background,
        upload_path,
        file.filename,
        rag_engine
    )
    
    return ProcessingStatus(
        status="processing",
        message=f"File {file.filename} uploaded successfully and is being processed"
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    skip: int = Query(0, ge=0, description="Number of documents to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of documents to return")
):
    """
    List all documents.
    
    Args:
        skip: Number of documents to skip
        limit: Number of documents to return
        
    Returns:
        List of documents
    """
    try:
        with Neo4jVectorStore() as store:
            # Get all documents (simple implementation)
            # In production, implement proper pagination in Neo4j
            stats = store.get_statistics()
            
            # For now, return empty list with count
            # Implement actual document listing in Neo4j
            return DocumentListResponse(
                documents=[],
                total=stats.get("document_count", 0)
            )
            
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Error retrieving documents"
        )


@router.get("/stats", response_model=DocumentStats)
async def get_statistics():
    """
    Get document statistics.
    
    Returns:
        Document statistics
    """
    try:
        with Neo4jVectorStore() as store:
            stats = store.get_statistics()
            
            # Calculate total size (simplified)
            upload_dir = settings.storage.upload_dir
            total_size_mb = sum(
                f.stat().st_size / (1024 * 1024)
                for f in upload_dir.glob("*.pdf")
                if f.is_file()
            )
            
            return DocumentStats(
                total_documents=stats.get("document_count", 0),
                total_chunks=stats.get("chunk_count", 0),
                total_size_mb=total_size_mb
            )
            
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Error retrieving statistics"
        )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """
    Get a specific document.
    
    Args:
        document_id: Document ID
        
    Returns:
        Document details
    """
    try:
        with Neo4jVectorStore() as store:
            doc = store.get_document(document_id)
            
            if not doc:
                raise HTTPException(
                    status_code=404,
                    detail="Document not found"
                )
                
            # Get chunk count
            chunks = store.get_document_chunks(document_id)
            
            return DocumentResponse(
                id=doc["id"],
                filename=doc["filename"],
                path=doc["path"],
                hash=doc["hash"],
                file_size_mb=doc["file_size_mb"],
                pages=doc.get("metadata", {}).get("pages", 0),
                chunks=len(chunks),
                created_at=str(doc.get("created_at", ""))
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Error retrieving document"
        )


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document.
    
    Args:
        document_id: Document ID
        
    Returns:
        Deletion status
    """
    try:
        with Neo4jVectorStore() as store:
            # Get document info before deletion
            doc = store.get_document(document_id)
            
            if not doc:
                raise HTTPException(
                    status_code=404,
                    detail="Document not found"
                )
                
            # Delete from database
            deleted = store.delete_document(document_id)
            
            if deleted:
                # Try to delete physical file
                try:
                    file_path = Path(doc["path"])
                    if file_path.exists():
                        file_path.unlink()
                except Exception as e:
                    logger.warning(f"Could not delete physical file: {str(e)}")
                    
                return {
                    "status": "deleted",
                    "message": f"Document {document_id} deleted successfully"
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to delete document"
                )
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Error deleting document"
        )











