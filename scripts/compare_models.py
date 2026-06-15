#!/usr/bin/env python3
"""Comparar el uso de modelos de embedding vs LLM."""

import sys
import time
import psutil
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logger import logger


def compare_models():
    """Demostrar la diferencia entre modelos de embedding y LLM."""
    
    print("🔬 Comparación de Modelos: Embedding vs LLM")
    print("=" * 60)
    
    # Texto de ejemplo
    test_text = "¿Cómo puedo instalar Python en mi computadora?"
    
    print(f"\nTexto de prueba: '{test_text}'")
    print("\n" + "-" * 60)
    
    # Test 1: Modelo de Embeddings
    print("\n1️⃣ MODELO DE EMBEDDINGS (nomic-embed-text)")
    print("-" * 40)
    
    try:
        from src.embeddings import EmbeddingGenerator
        
        # Medir tiempo y memoria
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        # Generar embedding
        generator = EmbeddingGenerator(model="nomic-embed-text")
        embedding = generator.generate_embedding(test_text)
        
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        print(f"✅ Embedding generado:")
        print(f"   - Dimensiones: {len(embedding)}")
        print(f"   - Primeros 5 valores: {embedding[:5]}")
        print(f"   - Tiempo: {end_time - start_time:.3f} segundos")
        print(f"   - Memoria usada: {end_memory - start_memory:.1f} MB")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("   Asegúrate de tener: ollama pull nomic-embed-text")
    
    print("\n" + "-" * 60)
    
    # Test 2: Modelo LLM
    print("\n2️⃣ MODELO LLM (gpt-oss:20b)")
    print("-" * 40)
    
    try:
        from src.rag import OllamaClient
        
        # Medir tiempo
        start_time = time.time()
        
        # Generar respuesta
        client = OllamaClient(model="gpt-oss:20b")
        
        # Simular generación de embedding con LLM (NO recomendado)
        prompt = f"Convert this text to a numerical vector representation: '{test_text}'"
        
        print("⚠️  Los LLMs NO están diseñados para generar embeddings")
        print("   - Serían muy lentos (~5-10 segundos por texto)")
        print("   - Usarían mucha memoria (~40GB)")
        print("   - Los embeddings no serían óptimos para búsqueda")
        
        # En cambio, mostrar para qué SÍ es bueno
        print("\n✅ Para lo que SÍ es excelente GPT-OSS:20b:")
        
        context = """
        Python se puede instalar descargando el instalador desde python.org.
        En Windows, ejecuta el instalador .exe y marca 'Add to PATH'.
        En macOS, usa Homebrew: brew install python3.
        En Linux, usa el gestor de paquetes: apt-get install python3.
        """
        
        prompt = f"Basándote en este contexto: {context}\n\nResponde: {test_text}"
        
        print(f"\n   Generando respuesta...")
        response = client.generate(prompt, max_tokens=100)
        
        end_time = time.time()
        
        print(f"\n   Respuesta: {response[:200]}...")
        print(f"   Tiempo: {end_time - start_time:.3f} segundos")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("   Asegúrate de tener: ollama pull gpt-oss:20b")
    
    print("\n" + "=" * 60)
    print("\n📊 RESUMEN")
    print("-" * 40)
    print("• nomic-embed-text: Rápido y eficiente para embeddings")
    print("• gpt-oss:20b: Potente para generar respuestas")
    print("• Cada modelo tiene su propósito específico")
    print("• Usar ambos es la estrategia óptima para RAG")


if __name__ == "__main__":
    compare_models()
