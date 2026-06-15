# Alternativas para Recursos Limitados

Si tu sistema no puede manejar ambos modelos, aquí hay alternativas:

## Opción 1: Modelos más pequeños

### Para LLM (en vez de gpt-oss:20b)
```bash
# Modelos más ligeros
ollama pull llama2:7b      # 3.8GB - Buena calidad
ollama pull mistral:7b     # 4.1GB - Excelente balance
ollama pull phi:latest     # 1.6GB - Muy ligero
ollama pull gemma:2b       # 1.4GB - Ultra ligero
```

### Para Embeddings (en vez de nomic-embed-text)
```bash
# Modelos de embedding más pequeños
ollama pull all-minilm:latest    # 46MB - Muy ligero
ollama pull all-minilm:33m       # 67MB - Buen balance
```

## Opción 2: Configuración Mínima

Para un sistema con 8GB de RAM:

```env
# En tu archivo .env
OLLAMA_MODEL=mistral:7b
OLLAMA_EMBEDDING_MODEL=all-minilm:latest
```

## Opción 3: Usar API Externa

Si no tienes recursos locales suficientes:

### OpenAI API
```python
# Modificar src/rag/ollama_client.py para usar OpenAI
from openai import OpenAI

client = OpenAI(api_key="tu-api-key")
```

### Hugging Face Inference API
- Embeddings: https://huggingface.co/inference-api
- Modelos gratuitos con límites

## Comparación de Recursos

| Configuración | RAM Necesaria | Calidad |
|--------------|---------------|---------|
| gpt-oss:20b + nomic-embed | ~45GB | Excelente |
| mistral:7b + nomic-embed | ~8GB | Muy Buena |
| phi + all-minilm | ~3GB | Aceptable |
| API Externa | ~2GB | Depende del servicio |

## Recomendaciones

1. **Para desarrollo/pruebas**: mistral:7b + all-minilm
2. **Para producción con recursos**: gpt-oss:20b + nomic-embed
3. **Para producción sin recursos**: APIs externas

## Script de Test de Recursos

```bash
# Verificar recursos disponibles
python3 scripts/check_resources.py
```

Este script te dirá qué configuración es mejor para tu sistema.










