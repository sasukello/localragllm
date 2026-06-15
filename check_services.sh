#!/bin/bash
# Script para verificar el estado de todos los servicios

echo "🔍 Verificando servicios del sistema RAG..."
echo "=========================================="
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Función para verificar servicio
check_service() {
    local name=$1
    local url=$2
    local port=$3
    
    if curl -s -o /dev/null -w "%{http_code}" "$url" | grep -q "200\|302\|301"; then
        echo -e "$name: ${GREEN}✅ OK${NC} - $url"
    else
        echo -e "$name: ${RED}❌ ERROR${NC} - Puerto $port"
    fi
}

# Verificar servicios Docker
echo "📦 Docker Compose:"
docker compose ps --format "table {{.Name}}\t{{.Status}}" | tail -n +2

echo ""
echo "🌐 Servicios Web:"
check_service "API Backend" "http://localhost:8000/api/health/" "8000"
check_service "Frontend Chat" "http://localhost:3001" "3001"
check_service "Grafana" "http://localhost:3000" "3000"
check_service "Prometheus" "http://localhost:9090" "9090"
check_service "Neo4j Browser" "http://localhost:7474" "7474"

echo ""
echo "📊 URLs de acceso:"
echo "  - Chat RAG: http://localhost:3001"
echo "  - Grafana: http://localhost:3000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Neo4j: http://localhost:7474"
echo ""










