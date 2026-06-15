#!/usr/bin/env python3
"""Test rápido de la API."""

import requests
import json
import time

# Test health
print("🔍 Verificando API...")
health = requests.get("http://localhost:8000/api/health/")
print(f"✅ Health: {health.json()}")

# Test query
print("\n📝 Haciendo consulta...")
start = time.time()

query_data = {
    "question": "¿Qué es Python?",
    "top_k": 2,
    "temperature": 0.1,
    "max_tokens": 100  # Limitar respuesta para que sea más rápida
}

print(f"Pregunta: {query_data['question']}")
print("⏳ Esperando respuesta (puede tardar 10-30 segundos con gpt-oss:20b)...")

try:
    response = requests.post(
        "http://localhost:8000/api/query",
        json=query_data,
        timeout=60  # 60 segundos timeout
    )
    
    if response.status_code == 200:
        result = response.json()
        elapsed = time.time() - start
        
        print(f"\n✅ Respuesta recibida en {elapsed:.1f} segundos")
        print(f"📄 Documentos consultados: {result['documents_retrieved']}")
        print("\n💬 Respuesta:")
        print("-" * 60)
        print(result['answer'])
        print("-" * 60)
        
        if result.get('sources'):
            print("\n📚 Fuentes:")
            for i, source in enumerate(result['sources'][:2]):
                print(f"{i+1}. {source['filename']} (Score: {source['score']:.2%})")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        
except requests.exceptions.Timeout:
    print("\n⏱️ TIMEOUT: La respuesta está tardando demasiado")
    print("💡 Considera usar un modelo más pequeño como mistral:7b")
except Exception as e:
    print(f"\n❌ Error: {str(e)}")


