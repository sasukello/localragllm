#!/usr/bin/env python3
"""Hacer consultas con timeout para evitar bloqueos."""

import sys
import signal
import click
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, TimeoutError

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logger import logger
from src.rag import RAGEngine


@click.command()
@click.option('--question', '-q', required=True, help='Pregunta a realizar')
@click.option('--timeout', '-t', default=30, help='Timeout en segundos (default: 30)')
@click.option('--model', '-m', help='Modelo a usar (opcional)')
def query_with_timeout(question: str, timeout: int, model: str = None):
    """Ejecutar consulta con timeout."""
    print(f"⏱️  Ejecutando consulta con timeout de {timeout} segundos...")
    print(f"❓ Pregunta: {question}")
    
    if model:
        print(f"🤖 Usando modelo: {model}")
        from src.rag import OllamaClient
        client = OllamaClient(model=model)
        rag_engine = RAGEngine(llm_client=client)
    else:
        rag_engine = RAGEngine()
    
    def run_query():
        return rag_engine.query(
            question=question,
            top_k=3,
            include_sources=True
        )
    
    # Execute with timeout
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(run_query)
        
        try:
            result = future.result(timeout=timeout)
            
            # Print results
            print(f"\n✅ Respuesta recibida en {result['processing_time']:.2f} segundos")
            print(f"📄 Documentos consultados: {result['documents_retrieved']}")
            print("\n" + "="*60)
            print("RESPUESTA:")
            print("="*60)
            print(result['answer'])
            
            if result.get('sources'):
                print("\n" + "-"*60)
                print("FUENTES:")
                print("-"*60)
                for i, source in enumerate(result['sources'][:3]):
                    print(f"\n{i+1}. {source['filename']} (Score: {source['score']:.2%})")
                    print(f"   {source['content_preview']}")
                    
        except TimeoutError:
            print(f"\n⏱️ TIMEOUT: La consulta excedió {timeout} segundos")
            print("\n💡 Sugerencias:")
            print("1. Usa un modelo más pequeño: --model mistral:7b")
            print("2. Aumenta el timeout: --timeout 60")
            print("3. Verifica que Ollama esté funcionando correctamente")
            print("4. Revisa el uso de CPU/RAM de tu sistema")
            
            # Cancel the query
            future.cancel()
            executor.shutdown(wait=False)
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            logger.error(f"Error in query: {str(e)}")


if __name__ == '__main__':
    query_with_timeout()










