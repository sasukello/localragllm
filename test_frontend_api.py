#!/usr/bin/env python3
"""Test de la API con los parámetros optimizados del frontend."""

import requests
import json
import time

print("🔍 Verificando API...")
health = requests.get("http://127.0.0.1:8000/api/health/")
print(f"✅ Health: {health.json()}")

print("\n📝 Haciendo consulta con parámetros optimizados...")
start = time.time()

query_data = {
    "question": "¿Qué tipos de datos existen en Python?",
    "include_sources": True,
    "max_tokens": 300,    # Como en el frontend
    "temperature": 0.3,   # Como en el frontend  
    "top_k": 3,          # Como en el frontend
}

print(f"Pregunta: {query_data['question']}")
print("⏳ Esperando respuesta con parámetros optimizados...")

try:
    response = requests.post(
        "http://127.0.0.1:8000/api/query/",
        json=query_data,
        timeout=300  # 5 minutos
    )
    
    if response.status_code == 200:
        result = response.json()
        elapsed = time.time() - start
        
        print(f"\n✅ Respuesta recibida en {elapsed:.1f} segundos")
        print(f"📄 Documentos consultados: {result['documents_retrieved']}")
        print(f"📏 Longitud de respuesta: {len(result['answer'])} caracteres")
        print("\n💬 Respuesta:")
        print("-" * 60)
        print(result['answer'][:500] + "..." if len(result['answer']) > 500 else result['answer'])
        print("-" * 60)
        
        print(f"\n⚡ Mejora de velocidad esperada:")
        print(f"   - Antes: ~186 segundos")
        print(f"   - Ahora: {elapsed:.1f} segundos")
        print(f"   - Mejora: {(186/elapsed):.1f}x más rápido")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        
except requests.exceptions.Timeout:
    print("\n⏱️ TIMEOUT: La respuesta está tardando demasiado")
except Exception as e:
    print(f"\n❌ Error: {str(e)}")










