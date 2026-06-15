#!/bin/bash
# Script para iniciar el sistema RAG completo

echo "🚀 Iniciando sistema Local LLM RAG..."
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Función para verificar si un puerto está en uso
check_port() {
    lsof -i :$1 > /dev/null 2>&1
    return $?
}

# Verificar Docker Compose (Neo4j, Redis, etc.)
echo "🐳 Verificando Docker Compose..."
if docker-compose ps | grep -q "Up"; then
    echo -e "${GREEN}✅ Docker Compose ya está corriendo${NC}"
else
    echo "📦 Iniciando Docker Compose..."
    docker-compose up -d
    sleep 10
fi

# Verificar Ollama
echo ""
echo "🤖 Verificando Ollama..."
if ! pgrep -x "ollama" > /dev/null; then
    echo "⚠️  Ollama no está corriendo. Por favor, inicia Ollama primero."
    echo "   Ejecuta: ollama serve"
    exit 1
else
    echo -e "${GREEN}✅ Ollama está corriendo${NC}"
fi

# Verificar backend
echo ""
echo "🔧 Verificando Backend API..."
if check_port 8000; then
    echo -e "${GREEN}✅ Backend ya está corriendo en puerto 8000${NC}"
else
    echo "📡 Iniciando Backend API..."
    cd "$(dirname "$0")"
    source venv/bin/activate
    python run.py &
    BACKEND_PID=$!
    echo "   PID del Backend: $BACKEND_PID"
    
    # Esperar a que el backend esté listo
    echo -n "   Esperando que el backend esté listo"
    for i in {1..30}; do
        if curl -s http://localhost:8000/api/health/ > /dev/null; then
            echo -e "\n${GREEN}   ✅ Backend listo!${NC}"
            break
        fi
        echo -n "."
        sleep 1
    done
fi

# Verificar frontend
echo ""
echo "🎨 Verificando Frontend..."
if check_port 3001; then
    echo -e "${GREEN}✅ Frontend ya está corriendo en puerto 3001${NC}"
else
    echo "🖥️  Iniciando Frontend..."
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    echo "   PID del Frontend: $FRONTEND_PID"
    sleep 5
fi

# Resumen
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✅ Sistema RAG iniciado correctamente!${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Servicios disponibles:"
echo "   📱 Chat Interface: http://localhost:3001"
echo "   🔧 API Backend:    http://localhost:8000"
echo "   📊 API Docs:       http://localhost:8000/docs"
echo "   📈 Grafana:        http://localhost:3000"
echo ""
echo "💡 Para detener todos los servicios:"
echo "   ./stop_chat.sh"
echo ""
echo "📝 Logs del backend en tiempo real:"
echo "   tail -f logs/app.log"
echo ""







