#!/usr/bin/env python3
"""Script para cambiar temporalmente a un modelo más pequeño."""

import sys
from pathlib import Path

print("""
🚀 Cambiar a Modelo Más Rápido
================================

El modelo gpt-oss:20b es muy grande (12GB) y puede ser lento.

Opciones de modelos más rápidos:

1. mistral:7b      - 4.1GB - Excelente balance calidad/velocidad ⭐
2. llama2:7b       - 3.8GB - Buena calidad
3. phi:latest      - 1.6GB - Muy rápido, calidad aceptable
4. tinyllama       - 638MB - Ultra rápido, calidad básica

Para cambiar temporalmente el modelo:

1. Descarga el modelo:
   ollama pull mistral:7b

2. Edita tu archivo .env:
   OLLAMA_MODEL=mistral:7b

3. O usa el modelo directamente en el código:
   
   from src.rag import RAGEngine, OllamaClient
   
   # Crear cliente con modelo específico
   client = OllamaClient(model="mistral:7b")
   rag = RAGEngine(llm_client=client)

💡 Recomendación: Usa mistral:7b para desarrollo
   Es 3x más rápido que gpt-oss:20b con buena calidad
""")

# Check which models are available
try:
    from src.rag import OllamaClient
    client = OllamaClient()
    models = client.list_models()
    
    print("\n📦 Modelos actualmente disponibles:")
    for model in models:
        print(f"   - {model}")
        
    print("\n🔧 Para instalar mistral:7b ejecuta:")
    print("   ollama pull mistral:7b")
    
except Exception as e:
    print(f"\nError verificando modelos: {e}")










