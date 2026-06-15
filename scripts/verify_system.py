#!/usr/bin/env python3
"""Verificar que el sistema RAG está funcionando correctamente."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.embeddings import Neo4jVectorStore
from src.rag import RAGEngine, OllamaClient
from src.core.logger import logger


def check_system():
    """Verificar todos los componentes del sistema."""
    print("🔍 Verificando Sistema RAG")
    print("=" * 50)
    
    # 1. Check Neo4j
    print("\n1️⃣ Neo4j:")
    try:
        with Neo4jVectorStore() as store:
            stats = store.get_statistics()
            print(f"   ✅ Conectado")
            print(f"   📄 Documentos: {stats['document_count']}")
            print(f"   📦 Chunks: {stats['chunk_count']}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False
    
    # 2. Check Ollama
    print("\n2️⃣ Ollama:")
    try:
        client = OllamaClient()
        models = client.list_models()
        print(f"   ✅ Conectado")
        print(f"   🤖 Modelos disponibles: {', '.join(models)}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False
    
    # 3. Test query
    print("\n3️⃣ Prueba de consulta:")
    try:
        rag = RAGEngine()
        result = rag.query("¿Qué es Python?", top_k=2)
        print(f"   ✅ Consulta exitosa")
        print(f"   📊 Documentos recuperados: {result['documents_retrieved']}")
        print(f"   ⏱️ Tiempo: {result['processing_time']:.2f}s")
        print(f"   💬 Respuesta: {result['answer'][:100]}...")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False
    
    print("\n" + "=" * 50)
    print("✨ ¡Sistema funcionando correctamente!")
    return True


if __name__ == "__main__":
    success = check_system()
    sys.exit(0 if success else 1)










