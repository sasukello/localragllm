#!/bin/bash
# Script para importar el dashboard manualmente a Grafana

echo "📊 Importando dashboard a Grafana..."

# Esperar a que Grafana esté listo
echo "⏳ Esperando que Grafana esté listo..."
until curl -s http://localhost:3000/api/health > /dev/null; do
    sleep 1
done

echo "✅ Grafana está listo"

# Leer el dashboard
DASHBOARD=$(cat config/grafana/dashboards/rag-system-dashboard.json)

# Crear el payload para la API
PAYLOAD=$(echo "$DASHBOARD" | jq '{dashboard: ., overwrite: true}')

# Importar usando la API de Grafana
echo "📤 Importando dashboard..."
RESPONSE=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -u admin:${GRAFANA_PASSWORD:-admin} \
    -d "$PAYLOAD" \
    http://localhost:3000/api/dashboards/db)

# Verificar resultado
if echo "$RESPONSE" | jq -e '.status == "success"' > /dev/null; then
    echo "✅ Dashboard importado exitosamente!"
    echo "🔗 URL: http://localhost:3000$(echo "$RESPONSE" | jq -r '.url')"
else
    echo "❌ Error al importar:"
    echo "$RESPONSE" | jq .
fi










