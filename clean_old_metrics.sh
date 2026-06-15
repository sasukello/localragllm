#!/bin/bash
# Script para limpiar métricas antiguas de Prometheus

echo "🧹 Limpiando métricas antiguas..."

# Obtener el ID del contenedor de Prometheus
PROM_CONTAINER=$(docker compose ps -q prometheus)

if [ -z "$PROM_CONTAINER" ]; then
    echo "❌ No se encontró el contenedor de Prometheus"
    exit 1
fi

echo "📊 Forzando recolección de basura en Prometheus..."
# Enviar señal SIGHUP para que Prometheus recargue la configuración
docker compose kill -s SIGHUP prometheus

echo "⏳ Esperando 5 segundos..."
sleep 5

echo "🔍 Verificando métricas actuales..."
curl -s 'http://localhost:9090/api/v1/query?query=up' | \
    jq -r '.data.result[] | select(.metric.job=="api") | "- \(.metric.instance): \(if .value[1] == "1" then "✅ UP" else "❌ DOWN" end)"'

echo ""
echo "💡 Si aún ves métricas del puerto 8001:"
echo "   1. Espera unos minutos para que se eliminen automáticamente"
echo "   2. O reinicia Prometheus: docker compose restart prometheus"
echo ""
echo "✅ Proceso completado"










