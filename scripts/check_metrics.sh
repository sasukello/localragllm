#!/bin/bash

# Script para verificar métricas de Neo4j y Redis

echo "📊 VERIFICACIÓN DE MÉTRICAS DEL SISTEMA"
echo "======================================="
echo ""

# Verificar exportadores
echo "🔍 Estado de los Exportadores:"
echo "------------------------------"

# Redis Exporter
REDIS_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9121/metrics)
if [ "$REDIS_STATUS" = "200" ]; then
    echo "✅ Redis Exporter: UP (puerto 9121)"
    REDIS_UP=$(curl -s http://localhost:9121/metrics | grep "^redis_up" | awk '{print $2}')
    echo "   Redis Status: $REDIS_UP (1=UP, 0=DOWN)"
else
    echo "❌ Redis Exporter: DOWN"
fi

echo ""

# Neo4j Exporter
NEO4J_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9400/metrics)
if [ "$NEO4J_STATUS" = "200" ]; then
    echo "✅ Neo4j Exporter: UP (puerto 9400)"
    NEO4J_METRICS=$(curl -s http://localhost:9400/metrics)
    echo "   Neo4j Status: $(echo "$NEO4J_METRICS" | grep "^neo4j_up" | awk '{print $2}') (1=UP, 0=DOWN)"
    echo "   Documentos: $(echo "$NEO4J_METRICS" | grep "^neo4j_documents_total" | awk '{print $2}')"
    echo "   Chunks: $(echo "$NEO4J_METRICS" | grep "^neo4j_chunks_total" | awk '{print $2}')"
    echo "   Conexiones activas: $(echo "$NEO4J_METRICS" | grep "^neo4j_connections_active" | awk '{print $2}')"
else
    echo "❌ Neo4j Exporter: DOWN"
fi

echo ""
echo "📈 Estado en Prometheus:"
echo "------------------------"

# Verificar targets en Prometheus
PROM_TARGETS=$(curl -s http://localhost:9090/api/v1/targets)

# Neo4j en Prometheus
NEO4J_HEALTH=$(echo "$PROM_TARGETS" | jq -r '.data.activeTargets[] | select(.labels.job=="neo4j") | .health')
if [ "$NEO4J_HEALTH" = "up" ]; then
    echo "✅ Neo4j en Prometheus: UP"
else
    echo "❌ Neo4j en Prometheus: DOWN"
fi

# Redis en Prometheus
REDIS_HEALTH=$(echo "$PROM_TARGETS" | jq -r '.data.activeTargets[] | select(.labels.job=="redis") | .health')
if [ "$REDIS_HEALTH" = "up" ]; then
    echo "✅ Redis en Prometheus: UP"
else
    echo "❌ Redis en Prometheus: DOWN"
fi

echo ""
echo "🔗 Enlaces útiles:"
echo "------------------"
echo "• Prometheus: http://localhost:9090/targets"
echo "• Grafana: http://localhost:3000"
echo "• Neo4j Browser: http://localhost:7474"
echo "• Redis Metrics: http://localhost:9121/metrics"
echo "• Neo4j Metrics: http://localhost:9400/metrics"
echo ""

echo "📊 Queries de ejemplo para Prometheus:"
echo "-------------------------------------"
echo "• Neo4j documentos: neo4j_documents_total"
echo "• Neo4j chunks: neo4j_chunks_total"
echo "• Redis memoria: redis_memory_used_bytes"
echo "• Redis comandos/seg: rate(redis_commands_processed_total[1m])"
echo ""








