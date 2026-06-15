# 🎯 Sistema de Monitoreo Completo

## ✅ Componentes Configurados

### 1. Exportadores de Métricas

#### Redis Exporter
- **Puerto**: 9121
- **Imagen**: oliver006/redis_exporter
- **Métricas disponibles**:
  - `redis_up` - Estado del servidor
  - `redis_memory_used_bytes` - Memoria utilizada
  - `redis_commands_processed_total` - Total de comandos procesados
  - `redis_connected_clients` - Clientes conectados
  - `redis_keyspace_keys` - Número de keys por base de datos

#### Neo4j Exporter (Custom)
- **Puerto**: 9400
- **Script**: `scripts/neo4j_exporter.py`
- **Métricas disponibles**:
  - `neo4j_up` - Estado de Neo4j
  - `neo4j_documents_total` - Total de documentos
  - `neo4j_chunks_total` - Total de chunks
  - `neo4j_connections_active` - Conexiones activas

### 2. Prometheus Targets

Todos los targets están configurados y activos:

```yaml
- job: 'api'           # API RAG en puerto 8000
- job: 'prometheus'    # Prometheus mismo en 9090
- job: 'neo4j'        # Neo4j Exporter en 9400
- job: 'redis'        # Redis Exporter en 9121
- job: 'grafana'      # Grafana en 3000
```

## 📊 Dashboards en Grafana

### Dashboard 1: Vista General del Sistema

```yaml
Row 1 - Estado del Sistema:
  - Panel: API Status (Stat)
  - Panel: Neo4j Status (Stat)
  - Panel: Redis Status (Stat)

Row 2 - Métricas de Base de Datos:
  - Panel: Documentos en Neo4j (Stat)
  - Panel: Chunks Totales (Stat)
  - Panel: Redis Memoria MB (Gauge)

Row 3 - Performance:
  - Panel: Requests/min (Time Series)
  - Panel: Redis Commands/sec (Time Series)
  - Panel: Neo4j Connections (Time Series)
```

### Queries Útiles

#### Estado General
```promql
# Todos los servicios UP
sum(up{job=~"api|neo4j|redis"})

# Estado individual
up{job="neo4j"}
up{job="redis"}
up{job="api"}
```

#### Neo4j Métricas
```promql
# Documentos totales
neo4j_documents_total

# Chunks totales
neo4j_chunks_total

# Crecimiento de documentos
increase(neo4j_documents_total[24h])
```

#### Redis Métricas
```promql
# Memoria usada en MB
redis_memory_used_bytes / 1024 / 1024

# Comandos por segundo
rate(redis_commands_processed_total[1m])

# Hit rate del cache
redis_keyspace_hits_total / (redis_keyspace_hits_total + redis_keyspace_misses_total)
```

#### API Métricas
```promql
# Requests por endpoint
sum by (endpoint) (rate(http_requests_total{job="api"}[5m]))

# Latencia p95 (si está disponible)
histogram_quantile(0.95, http_request_duration_seconds_bucket{job="api"})
```

## 🛠️ Scripts de Utilidad

### 1. Verificar Estado
```bash
./scripts/check_metrics.sh
```

### 2. Consultas Prometheus
```bash
./scripts/prometheus_queries.sh
```

### 3. Monitor de PDFs
```bash
./start_pdf_monitor.sh
```

## 🔧 Mantenimiento

### Reiniciar Exportadores
```bash
docker compose restart redis-exporter neo4j-exporter
```

### Ver Logs
```bash
docker compose logs -f redis-exporter
docker compose logs -f neo4j-exporter
```

### Actualizar Configuración
1. Editar `config/prometheus.yml`
2. Reiniciar: `docker compose restart prometheus`

## 📈 Alertas Sugeridas

### Neo4j Down
```yaml
alert: Neo4jDown
expr: neo4j_up == 0
for: 1m
annotations:
  summary: "Neo4j database is down"
```

### Redis Memory High
```yaml
alert: RedisMemoryHigh
expr: redis_memory_used_bytes > 1e9  # 1GB
for: 5m
annotations:
  summary: "Redis memory usage is high"
```

### Low Document Count
```yaml
alert: LowDocumentCount
expr: neo4j_documents_total < 1
for: 10m
annotations:
  summary: "No documents in the system"
```

## 🔍 Troubleshooting

### Si un exportador está DOWN:
1. Verificar logs: `docker compose logs [service-name]`
2. Reiniciar servicio: `docker compose restart [service-name]`
3. Verificar conectividad: `curl http://localhost:[port]/metrics`

### Si Prometheus no ve las métricas:
1. Verificar targets: http://localhost:9090/targets
2. Revisar configuración: `cat config/prometheus.yml`
3. Reiniciar Prometheus: `docker compose restart prometheus`

### Si Grafana no muestra datos:
1. Verificar datasource: Settings → Data Sources → Prometheus
2. Test connection
3. Verificar que las queries sean correctas

## 📚 URLs de Acceso

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000
- **Neo4j Browser**: http://localhost:7474
- **API Docs**: http://localhost:8000/docs
- **Redis Metrics**: http://localhost:9121/metrics
- **Neo4j Metrics**: http://localhost:9400/metrics








