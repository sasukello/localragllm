#!/bin/bash
# Script para actualizar el modelo en .env

echo "📝 Actualizando modelo a mistral:7b en .env..."

# Verificar si existe .env
if [ ! -f .env ]; then
    echo "❌ No se encuentra .env. Creándolo desde env.example..."
    cp env.example .env
fi

# Actualizar el modelo
if grep -q "OLLAMA_MODEL=gpt-oss:20b" .env; then
    sed -i '' 's/OLLAMA_MODEL=gpt-oss:20b/OLLAMA_MODEL=mistral:7b/' .env
    echo "✅ Modelo actualizado a mistral:7b"
else
    echo "⚠️  No se encontró OLLAMA_MODEL=gpt-oss:20b en .env"
    echo "   Por favor, edita manualmente tu .env y cambia:"
    echo "   OLLAMA_MODEL=gpt-oss:20b"
    echo "   Por:"
    echo "   OLLAMA_MODEL=mistral:7b"
fi

echo ""
echo "🔄 Ahora reinicia la API para usar el nuevo modelo:"
echo "   1. Presiona Ctrl+C para detener la API actual"
echo "   2. Ejecuta: ./venv/bin/python run.py"










