#!/bin/bash
# Script para ver logs del sistema RAG

echo "📋 Visor de Logs del Sistema RAG"
echo "================================"
echo ""

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Función para mostrar menú
show_menu() {
    echo "Selecciona qué logs quieres ver:"
    echo ""
    echo "1) 📱 API Backend (últimas 50 líneas)"
    echo "2) 🐳 Docker Compose (todos los servicios)"
    echo "3) 🗄️  Neo4j"
    echo "4) 🔄 Redis"
    echo "5) 📊 Prometheus"
    echo "6) 📈 Grafana"
    echo "7) 🔍 API en tiempo real (tail -f)"
    echo "8) 🎯 Buscar en logs"
    echo "9) 🗑️  Limpiar logs antiguos"
    echo "0) ❌ Salir"
    echo ""
}

# Función para buscar en logs
search_logs() {
    echo -e "${YELLOW}¿Qué quieres buscar en los logs?${NC}"
    read -p "Término de búsqueda: " search_term
    
    echo -e "\n${BLUE}Buscando '$search_term' en logs...${NC}\n"
    
    if [ -f "logs/app.log" ]; then
        echo -e "${GREEN}=== Resultados en API logs ===${NC}"
        grep -i --color=always "$search_term" logs/app.log | tail -20
    fi
    
    echo -e "\n${GREEN}=== Resultados en Docker logs ===${NC}"
    docker-compose logs --no-color | grep -i "$search_term" | tail -20
}

# Función para limpiar logs
clean_logs() {
    echo -e "${YELLOW}⚠️  Esto eliminará todos los logs antiguos${NC}"
    read -p "¿Estás seguro? [y/N] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Rotar logs de la API
        if [ -f "logs/app.log" ]; then
            mv logs/app.log "logs/app.log.$(date +%Y%m%d_%H%M%S).bak"
            echo -e "${GREEN}✅ Logs de API archivados${NC}"
        fi
        
        # Limpiar logs muy antiguos (más de 7 días)
        find logs -name "*.bak" -mtime +7 -delete 2>/dev/null
        echo -e "${GREEN}✅ Logs antiguos eliminados${NC}"
    fi
}

# Loop principal
while true; do
    show_menu
    read -p "Opción: " choice
    
    case $choice in
        1)
            echo -e "\n${BLUE}=== Logs del API Backend ===${NC}"
            if [ -f "logs/app.log" ]; then
                tail -50 logs/app.log
            else
                echo -e "${RED}No se encontraron logs de la API${NC}"
                echo "Asegúrate de que la API esté corriendo"
            fi
            ;;
        2)
            echo -e "\n${BLUE}=== Logs de Docker Compose ===${NC}"
            docker-compose logs --tail=50
            ;;
        3)
            echo -e "\n${BLUE}=== Logs de Neo4j ===${NC}"
            docker-compose logs --tail=50 neo4j
            ;;
        4)
            echo -e "\n${BLUE}=== Logs de Redis ===${NC}"
            docker-compose logs --tail=50 redis
            ;;
        5)
            echo -e "\n${BLUE}=== Logs de Prometheus ===${NC}"
            docker-compose logs --tail=50 prometheus
            ;;
        6)
            echo -e "\n${BLUE}=== Logs de Grafana ===${NC}"
            docker-compose logs --tail=50 grafana
            ;;
        7)
            echo -e "\n${BLUE}=== Logs de API en tiempo real ===${NC}"
            echo -e "${YELLOW}Presiona Ctrl+C para salir${NC}\n"
            if [ -f "logs/app.log" ]; then
                tail -f logs/app.log
            else
                echo -e "${RED}No se encontraron logs de la API${NC}"
            fi
            ;;
        8)
            search_logs
            ;;
        9)
            clean_logs
            ;;
        0)
            echo -e "${GREEN}👋 Saliendo...${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}Opción inválida${NC}"
            ;;
    esac
    
    echo ""
    read -p "Presiona Enter para continuar..."
    clear
done










