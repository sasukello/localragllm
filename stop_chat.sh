#!/bin/bash
# Script para detener el sistema RAG

echo "🛑 Deteniendo sistema Local LLM RAG..."
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Detener frontend
echo "🎨 Deteniendo Frontend..."
FRONTEND_PIDS=$(ps aux | grep -E "npm run dev|vite" | grep -v grep | awk '{print $2}')
if [ ! -z "$FRONTEND_PIDS" ]; then
    echo "$FRONTEND_PIDS" | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✅ Frontend detenido${NC}"
else
    echo "   No se encontró proceso del frontend"
fi

# Detener backend
echo ""
echo "🔧 Deteniendo Backend API..."
BACKEND_PIDS=$(ps aux | grep -E "python.*run.py|uvicorn.*main:app" | grep -v grep | awk '{print $2}')
if [ ! -z "$BACKEND_PIDS" ]; then
    echo "$BACKEND_PIDS" | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✅ Backend detenido${NC}"
else
    echo "   No se encontró proceso del backend"
fi

# Preguntar si detener Docker Compose
echo ""
read -p "🐳 ¿Deseas detener también Docker Compose (Neo4j, Redis, etc.)? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 Deteniendo Docker Compose..."
    docker-compose down
    echo -e "${GREEN}✅ Docker Compose detenido${NC}"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✅ Sistema detenido${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 Para reiniciar el sistema:"
echo "   ./start_chat.sh"
echo ""










