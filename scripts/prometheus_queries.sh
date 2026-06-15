#!/bin/bash

# Script con consultas útiles de Prometheus para el sistema RAG

echo "📊 CONSULTAS PROMETHEUS PARA EL SISTEMA RAG"
echo "=========================================="
echo ""

# Base URL de Prometheus
PROM_URL="http://localhost:9090"

# Función para hacer queries
query_prometheus() {
    local query="$1"
    local description="$2"
    
    echo "📈 $description"
    echo "Query: $query"
    echo "Resultado:"
    
    # Codificar la query para URL
    encoded_query=$(echo -n "$query" | jq -sRr @uri)
    
    # Hacer la consulta
    curl -s "${PROM_URL}/api/v1/query?query=${encoded_query}" | \
        jq -r '.data.result[] | "\(.metric | to_entries | map("\(.key)=\(.value)") | join(", ")) → \(.value[1])"' 2>/dev/null || \
        echo "Sin datos"
    
    echo ""
    echo "---"
    echo ""
}

# 1. Estado del API
query_prometheus 'up{job="api"}' "Estado del API (1=UP, 0=DOWN)"

# 2. Total de requests
query_prometheus 'http_requests_total{job="api"}' "Total de peticiones HTTP por endpoint"

# 3. Requests por minuto
query_prometheus 'rate(http_requests_total{job="api"}[1m]) * 60' "Peticiones por minuto"

# 4. Endpoints más usados
echo "📈 Top 5 Endpoints más usados"
echo "Query: topk(5, sum by (endpoint) (http_requests_total{job=\"api\"}))"
echo "Resultado:"
curl -s "${PROM_URL}/api/v1/query?query=topk(5,%20sum%20by%20(endpoint)%20(http_requests_total%7Bjob%3D%22api%22%7D))" | \
    jq -r '.data.result[] | "\(.metric.endpoint) → \(.value[1]) requests"' 2>/dev/null || echo "Sin datos"
echo ""
echo "---"
echo ""

# 5. Uso de memoria
query_prometheus 'process_resident_memory_bytes{job="api"} / 1024 / 1024' "Uso de memoria (MB)"

# 6. Información del sistema
echo "📈 Información del Sistema"
echo "Resultado:"
curl -s "${PROM_URL}/api/v1/query?query=python_info%7Bjob%3D%22api%22%7D" | \
    jq -r '.data.result[0].metric | "Python: \(.implementation) \(.major).\(.minor).\(.patchlevel)"' 2>/dev/null || echo "Sin datos"
echo ""

# Enlaces útiles
echo "🔗 ENLACES ÚTILES:"
echo "===================="
echo "• Prometheus UI: http://localhost:9090"
echo "• Prometheus Targets: http://localhost:9090/targets"
echo "• Grafana: http://localhost:3000"
echo "• API Metrics: http://localhost:8000/api/health/metrics"
echo ""

# Queries adicionales sugeridas
echo "💡 QUERIES ADICIONALES PARA PROBAR EN PROMETHEUS:"
echo "================================================"
echo ""
echo "# Latencia del 95 percentil (si está disponible):"
echo "histogram_quantile(0.95, http_request_duration_seconds_bucket{job=\"api\"})"
echo ""
echo "# Errores por minuto:"
echo "rate(http_requests_total{job=\"api\",status=~\"4..|5..\"}[1m]) * 60"
echo ""
echo "# Ratio de éxito:"
echo "sum(rate(http_requests_total{job=\"api\",status=\"200\"}[5m])) / sum(rate(http_requests_total{job=\"api\"}[5m]))"
echo ""
echo "# Threads activos:"
echo "process_threads{job=\"api\"}"
echo ""








