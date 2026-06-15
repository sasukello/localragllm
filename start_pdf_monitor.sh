#!/bin/bash

# Script para iniciar el monitor automático de PDFs

echo "🔄 Iniciando Monitor Automático de PDFs"
echo "======================================"

# Verificar si el entorno virtual existe
if [ ! -d "venv" ]; then
    echo "❌ Error: Entorno virtual no encontrado"
    echo "   Ejecuta primero: python -m venv venv"
    exit 1
fi

# Activar entorno virtual
source venv/bin/activate

# Instalar watchdog si no está instalado
echo "📦 Verificando dependencias..."
pip install watchdog >/dev/null 2>&1

# Verificar servicios
echo "🔍 Verificando servicios..."

# Verificar Ollama
if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo "❌ Ollama no está disponible"
    echo "   Inicia Ollama primero"
    exit 1
fi
echo "✅ Ollama activo"

# Verificar Neo4j
if ! docker compose ps 2>/dev/null | grep -q "neo4j.*Up"; then
    echo "❌ Neo4j no está activo"
    echo "   Ejecuta: docker compose up -d"
    exit 1
fi
echo "✅ Neo4j activo"

# Crear carpetas si no existen
mkdir -p data/raw_pdfs
mkdir -p data/processed_pdfs

echo ""
echo "📂 Carpeta monitoreada: ./data/raw_pdfs"
echo "💡 Coloca archivos PDF en esta carpeta para procesarlos automáticamente"
echo ""

# Ejecutar el monitor
python scripts/pdf_watcher.py
