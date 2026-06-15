# 📊 Configuración de Dashboards de Monitoreo

## 🎯 Arquitectura

```
[API RAG] --métricas--> [Prometheus] --consultas--> [Grafana] --visualiza--> [Dashboards]
```

## 🚀 Acceso Rápido

### Prometheus (Almacén de Métricas)
- **URL**: http://localhost:9090
- **Función**: Recolecta y almacena métricas

### Grafana (Visualización)
- **URL**: http://localhost:3000
- **Usuario**: admin
- **Contraseña**: La que configuraste (o "admin" si es primera vez)

## 📈 Configurar Dashboard en Grafana

### 1. Acceder a Grafana
1. Abre http://localhost:3000
2. Ingresa con admin/tu_contraseña

### 2. Verificar Datasource
1. Ve a **Configuration** → **Data Sources**
2. Deberías ver "Prometheus" configurado
3. Click en "Test" para verificar conexión

### 3. Crear un Dashboard Personalizado

#### Opción A: Usar el Dashboard Existente
1. Ve a **Dashboards** → **Browse**
2. Busca "Local LLM RAG System Monitor"
3. Abre el dashboard

#### Opción B: Crear Dashboard Nuevo
1. Click en **"+"** → **"Create"** → **"Dashboard"**
2. Click en **"Add visualization"**
3. Selecciona **"Prometheus"** como datasource

### 4. Métricas Disponibles del Sistema RAG

#### 📊 Métricas HTTP
```promql
# Total de peticiones por endpoint
http_requests_total{job="api"}

# Peticiones por segundo
rate(http_requests_total[5m])

# Latencia promedio
http_request_duration_seconds{job="api"}
```

#### 🔍 Métricas de Consultas RAG
```promql
# Total de consultas RAG
rag_queries_total

# Tiempo de procesamiento de consultas
rag_query_duration_seconds

# Documentos recuperados por consulta
rag_documents_retrieved
```

#### 📄 Métricas de PDFs
```promql
# PDFs procesados
pdf_processed_total

# Chunks creados
pdf_chunks_created_total

# Tiempo de procesamiento de PDFs
pdf_processing_duration_seconds
```

#### 💾 Métricas del Sistema
```promql
# Uso de CPU
process_cpu_seconds_total{job="api"}

# Uso de memoria
process_resident_memory_bytes{job="api"}

# Threads activos
process_threads{job="api"}
```

## 🎨 Ejemplos de Paneles

### Panel 1: Peticiones por Minuto
```yaml
Tipo: Time series
Query: rate(http_requests_total{job="api"}[1m]) * 60
Leyenda: {{method}} {{endpoint}}
```

### Panel 2: Estado del Sistema
```yaml
Tipo: Stat
Query: up{job="api"}
Transformación: 0 = Down, 1 = Up
Color: Rojo/Verde
```

### Panel 3: Tiempo de Respuesta
```yaml
Tipo: Gauge
Query: histogram_quantile(0.95, http_request_duration_seconds_bucket{job="api"})
Unidad: seconds
Umbrales: 1s (verde), 3s (amarillo), 5s (rojo)
```

### Panel 4: PDFs Procesados Hoy
```yaml
Tipo: Stat
Query: increase(pdf_processed_total[24h])
Unidad: short
Título: PDFs Procesados (24h)
```

## 🔧 Consultas Prometheus Útiles

### En la Consola de Prometheus (http://localhost:9090)

#### Ver todas las métricas disponibles:
```
http://localhost:9090/api/v1/label/__name__/values
```

#### Consultas directas:
```promql
# Estado del API
up{job="api"}

# Requests en los últimos 5 minutos
http_requests_total{job="api"}[5m]

# Top 5 endpoints más usados
topk(5, sum by (endpoint) (http_requests_total{job="api"}))
```

## 📋 Dashboard JSON Personalizado

Crea un archivo `custom-dashboard.json`:

```json
{
  "dashboard": {
    "title": "RAG System Custom Monitor",
    "panels": [
      {
        "title": "API Requests/min",
        "targets": [
          {
            "expr": "rate(http_requests_total{job=\"api\"}[1m]) * 60",
            "refId": "A"
          }
        ],
        "type": "timeseries"
      },
      {
        "title": "Query Processing Time",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rag_query_duration_seconds_bucket)",
            "refId": "A"
          }
        ],
        "type": "gauge"
      }
    ]
  }
}
```

### Importar Dashboard:
1. Ve a **Dashboards** → **Import**
2. Pega el JSON o sube el archivo
3. Selecciona "Prometheus" como datasource
4. Click "Import"

## 🔍 Debugging

### Verificar métricas del API:
```bash
curl http://localhost:8000/api/health/metrics | grep rag_
```

### Verificar targets en Prometheus:
```bash
curl http://localhost:9090/api/v1/targets
```

### Ver logs de Prometheus:
```bash
docker compose logs prometheus
```

## 💡 Tips

1. **Actualización automática**: Configura refresh en 5s-30s
2. **Variables**: Usa variables de dashboard para filtrar por endpoint
3. **Alertas**: Configura alertas para alta latencia o errores
4. **Anotaciones**: Marca eventos importantes (deploys, cambios)

## 🚨 Alertas Sugeridas

### Alta Latencia
```yaml
alert: HighLatency
expr: histogram_quantile(0.95, http_request_duration_seconds_bucket) > 5
for: 5m
labels:
  severity: warning
annotations:
  summary: "API latency is high"
```

### API Down
```yaml
alert: APIDown
expr: up{job="api"} == 0
for: 1m
labels:
  severity: critical
annotations:
  summary: "API is down"
```

## 📚 Recursos

- [Prometheus Query Language](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Grafana Panel Types](https://grafana.com/docs/grafana/latest/panels/)
- [PromQL Examples](https://prometheus.io/docs/prometheus/latest/querying/examples/)








