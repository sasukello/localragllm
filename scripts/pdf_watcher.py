#!/usr/bin/env python3
"""
PDF Watcher - Monitorea la carpeta raw_pdfs y procesa automáticamente nuevos archivos
"""

import os
import sys
import time
import shutil
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import subprocess
import json

# Agregar el directorio src al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from loguru import logger
from src.core.config import settings

class PDFHandler(FileSystemEventHandler):
    """Manejador de eventos para archivos PDF"""
    
    def __init__(self):
        self.processing = set()  # Archivos siendo procesados
        self.processed_file = Path("./data/.processed_pdfs.json")
        self.processed_pdfs = self._load_processed()
        
        # Crear carpeta de archivos procesados
        self.processed_dir = Path("./data/processed_pdfs")
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
    def _load_processed(self):
        """Cargar lista de PDFs ya procesados"""
        if self.processed_file.exists():
            try:
                with open(self.processed_file, 'r') as f:
                    return set(json.load(f))
            except:
                return set()
        return set()
    
    def _save_processed(self):
        """Guardar lista de PDFs procesados"""
        with open(self.processed_file, 'w') as f:
            json.dump(list(self.processed_pdfs), f, indent=2)
    
    def on_created(self, event):
        """Cuando se crea un nuevo archivo"""
        if not event.is_directory and event.src_path.endswith('.pdf'):
            # Esperar un momento para asegurar que el archivo se haya copiado completamente
            time.sleep(2)
            self._process_pdf(event.src_path)
    
    def on_moved(self, event):
        """Cuando se mueve un archivo a la carpeta"""
        if not event.is_directory and event.dest_path.endswith('.pdf'):
            time.sleep(2)
            self._process_pdf(event.dest_path)
    
    def _process_pdf(self, pdf_path):
        """Procesar un archivo PDF"""
        pdf_file = Path(pdf_path)
        pdf_name = pdf_file.name
        
        # Verificar si ya fue procesado
        if pdf_name in self.processed_pdfs:
            logger.info(f"📋 {pdf_name} ya fue procesado anteriormente, saltando...")
            return
        
        # Verificar si está siendo procesado
        if pdf_name in self.processing:
            logger.info(f"⏳ {pdf_name} ya está siendo procesado...")
            return
        
        # Verificar que el archivo existe y es válido
        if not pdf_file.exists() or pdf_file.stat().st_size == 0:
            logger.warning(f"⚠️ {pdf_name} no existe o está vacío")
            return
        
        logger.info(f"\n{'='*60}")
        logger.info(f"🆕 Nuevo PDF detectado: {pdf_name}")
        logger.info(f"📏 Tamaño: {pdf_file.stat().st_size / 1024 / 1024:.2f} MB")
        
        self.processing.add(pdf_name)
        
        try:
            # Ejecutar el script de ingesta
            logger.info(f"🚀 Iniciando procesamiento de {pdf_name}...")
            
            cmd = [
                sys.executable,
                "scripts/ingest_pdfs.py",
                "--input-dir", str(pdf_file.parent),
                "--file", pdf_name
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent.parent
            )
            
            if result.returncode == 0:
                logger.success(f"✅ {pdf_name} procesado exitosamente!")
                
                # Mover el archivo a procesados
                dest_path = self.processed_dir / pdf_name
                if dest_path.exists():
                    # Si ya existe, agregar timestamp
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    name_parts = pdf_name.rsplit('.', 1)
                    dest_path = self.processed_dir / f"{name_parts[0]}_{timestamp}.{name_parts[1]}"
                
                shutil.move(str(pdf_file), str(dest_path))
                logger.info(f"📁 Movido a: {dest_path}")
                
                # Marcar como procesado
                self.processed_pdfs.add(pdf_name)
                self._save_processed()
                
                # Mostrar resumen
                if "chunks created:" in result.stdout:
                    for line in result.stdout.split('\n'):
                        if "chunks created:" in line or "Total chunks:" in line:
                            logger.info(f"📊 {line.strip()}")
                
            else:
                logger.error(f"❌ Error procesando {pdf_name}")
                logger.error(f"Error: {result.stderr}")
                
        except Exception as e:
            logger.error(f"❌ Error inesperado procesando {pdf_name}: {str(e)}")
            
        finally:
            self.processing.discard(pdf_name)
            logger.info(f"{'='*60}\n")

def check_existing_pdfs(handler):
    """Verificar si hay PDFs no procesados en la carpeta"""
    raw_pdfs_dir = Path("./data/raw_pdfs")
    if not raw_pdfs_dir.exists():
        return
    
    pdfs = list(raw_pdfs_dir.glob("*.pdf"))
    unprocessed = [pdf for pdf in pdfs if pdf.name not in handler.processed_pdfs]
    
    if unprocessed:
        logger.info(f"\n🔍 Encontrados {len(unprocessed)} PDFs sin procesar:")
        for pdf in unprocessed:
            logger.info(f"  - {pdf.name}")
        
        response = input("\n¿Deseas procesarlos ahora? (s/n): ").lower()
        if response == 's':
            for pdf in unprocessed:
                handler._process_pdf(str(pdf))

def main():
    """Función principal"""
    logger.info("🔄 PDF Watcher - Sistema de Carga Automática")
    logger.info("=" * 60)
    
    # Verificar que el sistema esté listo
    try:
        import ollama
        ollama.Client().list()
        logger.success("✅ Ollama está activo")
    except Exception as e:
        logger.error(f"❌ Ollama no está disponible: {str(e)}")
        logger.error("   Inicia Ollama primero.")
        return
    
    # Verificar Neo4j
    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(
            settings.neo4j.uri,
            auth=(settings.neo4j.username, settings.neo4j.password)
        )
        driver.verify_connectivity()
        driver.close()
        logger.success("✅ Neo4j está activo")
    except Exception as e:
        logger.error(f"❌ Neo4j no está disponible: {str(e)}")
        logger.error("   Ejecuta: docker compose up -d")
        return
    
    # Crear carpetas necesarias
    Path("./data/raw_pdfs").mkdir(parents=True, exist_ok=True)
    Path("./data/processed_pdfs").mkdir(parents=True, exist_ok=True)
    
    # Configurar el observador
    event_handler = PDFHandler()
    observer = Observer()
    observer.schedule(event_handler, "./data/raw_pdfs", recursive=False)
    
    # Verificar PDFs existentes
    check_existing_pdfs(event_handler)
    
    # Iniciar monitoreo
    observer.start()
    logger.info("\n📂 Monitoreando carpeta: ./data/raw_pdfs")
    logger.info("💡 Coloca archivos PDF en esta carpeta para procesarlos automáticamente")
    logger.info("🛑 Presiona Ctrl+C para detener\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logger.info("\n👋 Deteniendo monitor...")
    
    observer.join()
    logger.info("✅ Monitor detenido")

if __name__ == "__main__":
    main()
