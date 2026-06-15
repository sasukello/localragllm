# 📊 Monitoreo de Neo4j con Prometheus

## ❌ Por qué no ves métricas de Neo4j

Neo4j **NO expone métricas en formato Prometheus de forma nativa**. Los puertos disponibles son:

- **7474**: Neo4j Browser (UI web)
- **7687**: Bolt protocol (conexiones de aplicaciones)
- **NO hay puerto 2004** ni endpoint `/metrics`

## 🔧 Soluciones para Monitorear Neo4j

### Opción 1: Usar Neo4j Built-in Metrics (Sin Prometheus)

Neo4j tiene su propio sistema de métricas accesible via:

```cypher
-- En Neo4j Browser
CALL dbms.listQueries();
CALL dbms.listTransactions();
CALL dbms.listConnections();
```

### Opción 2: Instalar Neo4j Prometheus Exporter

Para integrar con Prometheus, necesitas un exportador adicional:

#### 1. Agregar el exportador a docker-compose.yml:

```yaml
  neo4j-exporter:
    image: hectorm/neo4j-prometheus-exporter:latest
    container_name: llm_rag_neo4j_exporter
    environment:
      - NEO4J_HOST=neo4j:7687
      - NEO4J_USER=neo4j
      - NEO4J_PASSWORD=password123
    ports:
      - "9400:9400"
    depends_on:
      - neo4j
```

#### 2. Actualizar prometheus.yml:

```yaml
  - job_name: 'neo4j'
    static_configs:
      - targets: ['host.docker.internal:9400']
    metrics_path: '/metrics'
```

### Opción 3: Usar métricas JMX (Avanzado)

Neo4j expone métricas via JMX que pueden ser exportadas:

1. Habilitar JMX en Neo4j
2. Usar JMX Exporter
3. Configurar Prometheus

## 📈 Métricas Importantes de Neo4j

Si configuras un exportador, las métricas clave son:

- **Transacciones activas**: `neo4j_transaction_active`
- **Queries en ejecución**: `neo4j_query_running`
- **Uso de memoria heap**: `neo4j_heap_used`
- **Conexiones activas**: `neo4j_bolt_connections`
- **Nodos totales**: `neo4j_node_count`

## 🎯 Para tu Sistema RAG

### Métricas Actuales Disponibles

Sin exportador adicional, puedes monitorear Neo4j indirectamente:

1. **Desde el API RAG**:
   - Tiempo de respuesta de queries
   - Errores de conexión
   - Documentos procesados

2. **Queries manuales en Neo4j**:
   ```cypher
   -- Contar documentos y chunks
   MATCH (d:Document) 
   WITH count(d) as docs
   MATCH (c:Chunk)
   RETURN docs as Documentos, count(c) as Chunks
   ```

3. **Docker stats**:
   ```bash
   docker stats llm_rag_neo4j
   ```

## ✅ Estado Actual

He comentado la configuración de Neo4j en Prometheus para evitar errores. 

Los targets activos ahora son:
- ✅ API (puerto 8000)
- ✅ Prometheus (puerto 9090)
- ✅ Grafana (puerto 3000)

## 🚀 Si necesitas métricas de Neo4j

1. **Opción simple**: Usa queries Cypher para estadísticas
2. **Opción completa**: Instala neo4j-prometheus-exporter
3. **Opción Docker**: Monitorea con `docker stats`

## 📊 Dashboard Alternativo

Mientras tanto, puedes crear un panel en Grafana que consulte el API:

```promql
# Verificar conectividad con Neo4j (indirectamente)
up{job="api"} # Si el API está UP, Neo4j funciona

# Latencia de queries RAG (incluye tiempo de Neo4j)
http_request_duration_seconds{endpoint="/api/query/"}
```








