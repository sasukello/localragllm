#!/usr/bin/env python3
"""Ingest PDF documents into the RAG system."""

import sys
import click
from pathlib import Path
from typing import Optional

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logger import logger
from src.ingestion import PDFProcessor, TextSplitter
from src.rag import RAGEngine


@click.command()
@click.option(
    "--input-dir",
    "-i",
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path),
    required=True,
    help="Directory containing PDF files to ingest"
)
@click.option(
    "--recursive",
    "-r",
    is_flag=True,
    default=False,
    help="Process PDFs recursively in subdirectories"
)
@click.option(
    "--chunk-size",
    "-c",
    type=int,
    default=None,
    help="Override default chunk size"
)
@click.option(
    "--chunk-overlap",
    "-o",
    type=int,
    default=None,
    help="Override default chunk overlap"
)
@click.option(
    "--file",
    "-f",
    type=str,
    default=None,
    help="Process only this specific PDF file"
)
def ingest_pdfs(
    input_dir: Path,
    recursive: bool,
    chunk_size: Optional[int],
    chunk_overlap: Optional[int],
    file: Optional[str]
):
    """Ingest PDF documents into the RAG system."""
    logger.info(f"Starting PDF ingestion from {input_dir}")
    
    # Find PDF files
    if file:
        # Process specific file
        pdf_path = input_dir / file
        if pdf_path.exists() and pdf_path.suffix == '.pdf':
            pdf_files = [pdf_path]
        else:
            logger.error(f"File not found or not a PDF: {pdf_path}")
            return
    elif recursive:
        pdf_files = list(input_dir.glob("**/*.pdf"))
    else:
        pdf_files = list(input_dir.glob("*.pdf"))
        
    if not pdf_files:
        logger.warning(f"No PDF files found in {input_dir}")
        return
        
    logger.info(f"Found {len(pdf_files)} PDF files to process")
    
    # Initialize components
    pdf_processor = PDFProcessor()
    text_splitter = TextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    rag_engine = RAGEngine()
    
    # Process statistics
    success_count = 0
    error_count = 0
    total_chunks = 0
    
    # Process each PDF
    for pdf_file in pdf_files:
        try:
            logger.info(f"Processing: {pdf_file.name}")
            
            # Extract text from PDF
            pdf_data = pdf_processor.process_pdf(pdf_file)
            
            # Split into chunks
            chunks = text_splitter.split_text(
                pdf_data["text"],
                metadata={
                    "filename": pdf_file.name,
                    "pages": pdf_data["metadata"]["pages"]
                }
            )
            
            # Add chunks to document data
            pdf_data["chunks"] = chunks
            
            # Add to RAG system
            stats = rag_engine.add_documents([pdf_data])
            
            success_count += 1
            total_chunks += stats["chunks_added"]
            
            logger.info(
                f"Successfully processed {pdf_file.name}: "
                f"{stats['chunks_added']} chunks added"
            )
            
        except Exception as e:
            error_count += 1
            logger.error(f"Error processing {pdf_file.name}: {str(e)}")
            
    # Summary
    logger.info("=" * 50)
    logger.info("Ingestion Summary:")
    logger.info(f"Total PDFs processed: {success_count}/{len(pdf_files)}")
    logger.info(f"Total chunks created: {total_chunks}")
    logger.info(f"Errors: {error_count}")
    
    if error_count > 0:
        logger.warning(f"{error_count} files failed to process")


if __name__ == "__main__":
    ingest_pdfs()
