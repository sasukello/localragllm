"""PDF processing module for text extraction."""

import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Union
import uuid

import pypdf
import pdfplumber
from tqdm import tqdm

from ..core.config import settings
from ..core.logger import logger


class PDFProcessor:
    """Process PDF files and extract text content."""
    
    def __init__(self):
        """Initialize PDF processor."""
        self.extraction_method = settings.pdf.extraction_method
        self.max_pdf_size_mb = settings.pdf.max_pdf_size_mb
        
    def process_pdf(self, pdf_path: Union[str, Path]) -> Dict[str, any]:
        """
        Process a single PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        pdf_path = Path(pdf_path)
        
        # Validate file
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
        if not pdf_path.suffix.lower() == '.pdf':
            raise ValueError(f"File is not a PDF: {pdf_path}")
            
        # Check file size
        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.max_pdf_size_mb:
            raise ValueError(f"PDF file too large: {file_size_mb:.2f} MB (max: {self.max_pdf_size_mb} MB)")
            
        logger.info(f"Processing PDF: {pdf_path.name} ({file_size_mb:.2f} MB)")
        
        # Extract text based on method
        if self.extraction_method == "pdfplumber":
            text, metadata = self._extract_with_pdfplumber(pdf_path)
        else:
            text, metadata = self._extract_with_pypdf(pdf_path)
            
        # Calculate document hash
        doc_hash = self._calculate_file_hash(pdf_path)
        
        # Prepare result
        result = {
            "id": str(uuid.uuid4()),
            "filename": pdf_path.name,
            "path": str(pdf_path.absolute()),
            "hash": doc_hash,
            "text": text,
            "metadata": metadata,
            "file_size_mb": file_size_mb,
            "extraction_method": self.extraction_method
        }
        
        logger.info(f"Successfully processed PDF: {pdf_path.name}")
        return result
        
    def _extract_with_pdfplumber(self, pdf_path: Path) -> tuple[str, Dict]:
        """
        Extract text using pdfplumber.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        text_pages = []
        metadata = {
            "pages": 0,
            "page_details": []
        }
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                metadata["pages"] = len(pdf.pages)
                
                # Extract metadata
                if pdf.metadata:
                    metadata["pdf_metadata"] = {
                        k: str(v) if v else None 
                        for k, v in pdf.metadata.items()
                    }
                
                # Extract text from each page
                for i, page in enumerate(tqdm(pdf.pages, desc="Extracting pages")):
                    page_text = page.extract_text()
                    if page_text:
                        text_pages.append(page_text)
                        metadata["page_details"].append({
                            "page_number": i + 1,
                            "chars": len(page_text),
                            "width": page.width,
                            "height": page.height
                        })
                        
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {str(e)}")
            raise
            
        return "\n\n".join(text_pages), metadata
        
    def _extract_with_pypdf(self, pdf_path: Path) -> tuple[str, Dict]:
        """
        Extract text using pypdf.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        text_pages = []
        metadata = {
            "pages": 0,
            "page_details": []
        }
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = pypdf.PdfReader(file)
                metadata["pages"] = len(reader.pages)
                
                # Extract metadata
                if reader.metadata:
                    metadata["pdf_metadata"] = {
                        k: str(v) if v else None 
                        for k, v in reader.metadata.items()
                    }
                
                # Extract text from each page
                for i, page in enumerate(tqdm(reader.pages, desc="Extracting pages")):
                    page_text = page.extract_text()
                    if page_text:
                        text_pages.append(page_text)
                        metadata["page_details"].append({
                            "page_number": i + 1,
                            "chars": len(page_text)
                        })
                        
        except Exception as e:
            logger.error(f"Error extracting text with pypdf: {str(e)}")
            raise
            
        return "\n\n".join(text_pages), metadata
        
    def _calculate_file_hash(self, file_path: Path) -> str:
        """
        Calculate SHA256 hash of a file.
        
        Args:
            file_path: Path to file
            
        Returns:
            SHA256 hash string
        """
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
        
    def process_directory(self, directory_path: Union[str, Path]) -> List[Dict]:
        """
        Process all PDF files in a directory.
        
        Args:
            directory_path: Path to directory containing PDFs
            
        Returns:
            List of processed PDF results
        """
        directory_path = Path(directory_path)
        
        if not directory_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
            
        if not directory_path.is_dir():
            raise ValueError(f"Path is not a directory: {directory_path}")
            
        # Find all PDF files
        pdf_files = list(directory_path.glob("**/*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files in {directory_path}")
        
        results = []
        errors = []
        
        for pdf_file in tqdm(pdf_files, desc="Processing PDFs"):
            try:
                result = self.process_pdf(pdf_file)
                results.append(result)
            except Exception as e:
                logger.error(f"Error processing {pdf_file.name}: {str(e)}")
                errors.append({
                    "file": str(pdf_file),
                    "error": str(e)
                })
                
        logger.info(f"Successfully processed {len(results)} PDFs, {len(errors)} errors")
        
        if errors:
            logger.warning(f"Errors encountered: {errors}")
            
        return results
