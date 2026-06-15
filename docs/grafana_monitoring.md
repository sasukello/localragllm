# 📊 Guía de Monitoreo con Grafana

## 🚀 Acceso a Grafana

1. **URL**: http://localhost:3000
2. **Usuario**: admin
3. **Contraseña**: La que configuraste en el primer login

## 📈 Dashboards Disponibles

### Dashboard Principal: "Local LLM RAG System Monitor"

Este dashboard muestra:

#### Panel Superior (Métricas en Tiempo Real)
- **API Health Status**: Estado del servidor (UP ✅ / DOWN ❌)
- **Total API Requests**: Solicitudes por minuto
- **Average Response Time**: Tiempo promedio de respuesta
- **Active Documents**: Documentos activos en Neo4j

#### Gráficos de Rendimiento
- **API Request Rate**: Tasa de solicitudes por endpoint
- **Response Time Distribution**: Percentiles 95 y 99 de tiempos de respuesta
- **RAG Query Performance**: Rendimiento de consultas RAG
- **Error Rate**: Tasa de errores 4xx y 5xx

## 🔧 Configuración Manual de Dashboards

### 1. Acceder a Grafana
```
http://localhost:3000
```

### 2. Importar Dashboard Automático
El dashboard se carga automáticamente desde:
```
config/grafana/dashboards/rag-system-dashboard.json
```

### 3. Crear Dashboard Personalizado

1. Click en "+" → "Create Dashboard"
2. Click en "Add visualization"
3. Selecciona "Prometheus" como datasource

### 4. Queries Útiles de Prometheus

#### Métricas de API:
```promql
# Requests por segundo
rate(fastapi_requests_total[5m])

# Tiempo promedio de respuesta
rate(fastapi_request_duration_seconds_sum[5m]) / rate(fastapi_request_duration_seconds_count[5m])

# Percentil 95 de tiempo de respuesta
histogram_quantile(0.95, rate(fastapi_request_duration_seconds_bucket[5m]))
```

#### Métricas de RAG:
```promql
# Documentos totales
rag_documents_total

# Chunks totales
rag_chunks_total

# Tiempo de consulta RAG
rag_query_duration_seconds
```

## 📋 Ver Logs

### Opción 1: Script de Logs (Recomendado)
```bash
./view_logs.sh
```

Este script te permite:
- Ver logs de cada servicio
- Buscar en logs
- Ver logs en tiempo real
- Limpiar logs antiguos

### Opción 2: Comandos Directos

#### Logs de la API:
```bash
tail -f logs/app.log
```

#### Logs de Docker:
```bash
# Todos los servicios
docker compose logs -f

# Servicio específico
docker compose logs -f neo4j
docker compose logs -f grafana
```

#### Buscar en logs:
```bash
# Buscar errores
grep -i error logs/app.log

# Buscar consultas lentas
grep -i "processing time" logs/app.log | grep -E "[0-9]{2,}\.[0-9]+"
```

## 🎯 Alertas Sugeridas

Puedes configurar alertas en Grafana para:

1. **API Down**: Cuando `up{job="api"}` = 0
2. **Alto tiempo de respuesta**: Cuando el percentil 95 > 10s
3. **Alta tasa de errores**: Cuando errores 5xx > 1%
4. **Consultas RAG lentas**: Cuando `rag_query_duration_seconds` > 30s

## 🔍 Troubleshooting

### Grafana no muestra datos:
1. Verifica que Prometheus esté corriendo:
   ```bash
   docker compose ps prometheus
   ```

2. Verifica que la API exponga métricas:
   ```bash
   curl http://localhost:8001/api/health/metrics
   ```

3. Revisa la conexión en Grafana:
   - Settings → Data Sources → Prometheus
   - Click "Test" para verificar

### Dashboard vacío:
1. Espera 1-2 minutos para que se acumulen métricas
2. Ajusta el rango de tiempo (arriba a la derecha)
3. Verifica que el datasource sea "Prometheus"

## 📊 Métricas Personalizadas

Para agregar tus propias métricas:

1. En el código Python:
```python
from prometheus_client import Counter, Histogram, Gauge

# Contador
pdf_processed = Counter('pdf_processed_total', 'Total PDFs processed')

# Histograma
embedding_time = Histogram('embedding_generation_seconds', 'Time to generate embeddings')

# Gauge
active_queries = Gauge('active_queries', 'Number of active queries')
```

2. En Grafana, usa las métricas:
```promql
pdf_processed_total
rate(embedding_generation_seconds_sum[5m])
active_queries
```

## 🚨 Monitoreo Avanzado

### Logs estructurados con Loki (Opcional)
Si quieres consultar logs desde Grafana:

1. Agrega Loki a docker-compose.yml
2. Configura promtail para enviar logs
3. Agrega Loki como datasource en Grafana

### Trazas con Jaeger (Opcional)
Para rastrear el flujo completo de las consultas:

1. Instrumenta el código con OpenTelemetry
2. Agrega Jaeger a docker-compose.yml
3. Visualiza trazas en Grafana

---

💡 **Tip**: Guarda tus dashboards personalizados exportándolos como JSON desde Grafana → Dashboard settings → JSON Model










