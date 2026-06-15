#!/bin/bash
# Script para iniciar todos los servicios del sistema RAG

echo "🚀 Iniciando Sistema Local LLM RAG"
echo "=================================="

# Colores para output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Función para verificar servicios
check_service() {
    if lsof -Pi :$2 -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${GREEN}✓${NC} $1 está corriendo en puerto $2"
        return 0
    else
        echo -e "${RED}✗${NC} $1 no está corriendo"
        return 1
    fi
}

# 1. Verificar Docker
echo -e "\n${YELLOW}1. Verificando Docker...${NC}"
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Docker no está corriendo. Por favor, inicia Docker Desktop.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker está corriendo${NC}"

# 2. Iniciar servicios Docker
echo -e "\n${YELLOW}2. Iniciando servicios Docker...${NC}"
docker-compose up -d
sleep 5

# 3. Verificar servicios
echo -e "\n${YELLOW}3. Verificando servicios...${NC}"
check_service "Neo4j" 7687
check_service "Redis" 6379

# 4. Verificar Ollama
echo -e "\n${YELLOW}4. Verificando Ollama...${NC}"
if ! command -v ollama &> /dev/null; then
    echo -e "${RED}Ollama no está instalado${NC}"
    echo "Instala con: curl -fsSL https://ollama.com/install.sh | sh"
    exit 1
fi

if ! check_service "Ollama" 11434; then
    echo "Iniciando Ollama..."
    ollama serve > /dev/null 2>&1 &
    sleep 3
fi

# 5. Activar entorno virtual e instalar dependencias
echo -e "\n${YELLOW}5. Configurando entorno Python...${NC}"
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencias Python instaladas${NC}"

# 6. Inicializar base de datos
echo -e "\n${YELLOW}6. Inicializando base de datos...${NC}"
python scripts/init_db.py

# 7. Iniciar API Backend
echo -e "\n${YELLOW}7. Iniciando API Backend...${NC}"
python run.py &
BACKEND_PID=$!
sleep 5

if check_service "API Backend" 8000; then
    echo -e "${GREEN}✓ Backend iniciado (PID: $BACKEND_PID)${NC}"
else
    echo -e "${RED}Error al iniciar el backend${NC}"
    exit 1
fi

# 8. Iniciar Frontend
echo -e "\n${YELLOW}8. Iniciando Frontend...${NC}"
cd frontend
if [ ! -d "node_modules" ]; then
    echo "Instalando dependencias del frontend..."
    npm install
fi

npm run dev &
FRONTEND_PID=$!
cd ..

sleep 5
if check_service "Frontend" 3000; then
    echo -e "${GREEN}✓ Frontend iniciado (PID: $FRONTEND_PID)${NC}"
else
    echo -e "${RED}Error al iniciar el frontend${NC}"
fi

# Resumen
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}✨ Sistema RAG iniciado exitosamente!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "📍 Servicios disponibles:"
echo "   • Frontend: http://localhost:3000"
echo "   • API Docs: http://localhost:8000/docs"
echo "   • Neo4j Browser: http://localhost:7474"
echo ""
echo "💡 Para detener todos los servicios:"
echo "   Presiona Ctrl+C"
echo ""
echo "🚀 ¡Abre http://localhost:3000 para comenzar!"

# Función para limpiar al salir
cleanup() {
    echo -e "\n${YELLOW}Deteniendo servicios...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    docker-compose down
    echo -e "${GREEN}✓ Servicios detenidos${NC}"
    exit 0
}

# Capturar Ctrl+C
trap cleanup INT

# Mantener el script corriendo
while true; do
    sleep 1
done
