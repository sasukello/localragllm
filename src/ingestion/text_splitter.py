"""Text splitting module for chunking documents."""

import re
from typing import Dict, List, Optional
import uuid

from langchain.text_splitter import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
    TokenTextSplitter
)

from ..core.config import settings
from ..core.logger import logger


class TextSplitter:
    """Split text into chunks for embedding and storage."""
    
    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
        separator: str = "\n\n"
    ):
        """
        Initialize text splitter.
        
        Args:
            chunk_size: Size of each text chunk
            chunk_overlap: Overlap between chunks
            separator: Separator for splitting
        """
        self.chunk_size = chunk_size or settings.pdf.chunk_size
        self.chunk_overlap = chunk_overlap or settings.pdf.chunk_overlap
        self.separator = separator
        
        # Initialize splitters
        self._init_splitters()
        
    def _init_splitters(self):
        """Initialize different text splitters."""
        # Recursive character splitter (default)
        self.recursive_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )
        
        # Character splitter
        self.char_splitter = CharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separator=self.separator,
            length_function=len,
        )
        
        # Token splitter (for more precise token counting)
        try:
            self.token_splitter = TokenTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
            )
        except Exception as e:
            logger.warning(f"Could not initialize token splitter: {str(e)}")
            self.token_splitter = None
            
    def split_text(
        self,
        text: str,
        metadata: Optional[Dict] = None,
        splitter_type: str = "recursive"
    ) -> List[Dict]:
        """
        Split text into chunks.
        
        Args:
            text: Text to split
            metadata: Optional metadata to attach to chunks
            splitter_type: Type of splitter to use
            
        Returns:
            List of chunks with metadata
        """
        if not text:
            logger.warning("Empty text provided for splitting")
            return []
            
        # Clean text
        text = self._clean_text(text)
        
        # Select splitter
        if splitter_type == "recursive":
            splitter = self.recursive_splitter
        elif splitter_type == "character":
            splitter = self.char_splitter
        elif splitter_type == "token" and self.token_splitter:
            splitter = self.token_splitter
        else:
            logger.warning(f"Unknown splitter type: {splitter_type}, using recursive")
            splitter = self.recursive_splitter
            
        # Split text
        try:
            chunks = splitter.split_text(text)
        except Exception as e:
            logger.error(f"Error splitting text: {str(e)}")
            raise
            
        # Create chunk documents
        chunk_docs = []
        for i, chunk in enumerate(chunks):
            chunk_doc = {
                "id": str(uuid.uuid4()),
                "content": chunk,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "chunk_size": len(chunk),
                "metadata": metadata or {}
            }
            chunk_docs.append(chunk_doc)
            
        logger.info(f"Split text into {len(chunk_docs)} chunks")
        return chunk_docs
        
    def split_documents(
        self,
        documents: List[Dict],
        splitter_type: str = "recursive"
    ) -> List[Dict]:
        """
        Split multiple documents into chunks.
        
        Args:
            documents: List of documents to split
            splitter_type: Type of splitter to use
            
        Returns:
            List of all chunks from all documents
        """
        all_chunks = []
        
        for doc in documents:
            # Extract text and metadata
            text = doc.get("text", "")
            metadata = {
                "source_id": doc.get("id"),
                "filename": doc.get("filename"),
                "file_hash": doc.get("hash"),
                **doc.get("metadata", {})
            }
            
            # Split document
            chunks = self.split_text(text, metadata, splitter_type)
            
            # Add document reference to chunks
            for chunk in chunks:
                chunk["document_id"] = doc.get("id")
                
            all_chunks.extend(chunks)
            
        logger.info(f"Split {len(documents)} documents into {len(all_chunks)} chunks")
        return all_chunks
        
    def _clean_text(self, text: str) -> str:
        """
        Clean text for better splitting.
        
        Args:
            text: Text to clean
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common PDF extraction issues
        text = text.replace('\x00', '')  # Remove null bytes
        text = text.replace('\uf0b7', '•')  # Replace bullet points
        
        # Normalize line breaks
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\r', '\n', text)
        
        # Remove page numbers (common patterns)
        text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
        
        # Trim
        text = text.strip()
        
        return text
        
    def calculate_optimal_chunk_size(
        self,
        text: str,
        target_chunks: int = 10
    ) -> tuple[int, int]:
        """
        Calculate optimal chunk size based on text length.
        
        Args:
            text: Text to analyze
            target_chunks: Target number of chunks
            
        Returns:
            Tuple of (chunk_size, chunk_overlap)
        """
        text_length = len(text)
        
        # Calculate chunk size
        chunk_size = max(100, text_length // target_chunks)
        
        # Limit chunk size
        chunk_size = min(chunk_size, 2000)
        
        # Calculate overlap (10-20% of chunk size)
        chunk_overlap = int(chunk_size * 0.15)
        
        logger.info(
            f"Calculated optimal chunk size: {chunk_size}, "
            f"overlap: {chunk_overlap} for text of length {text_length}"
        )
        
        return chunk_size, chunk_overlap




