# 🔍 Consultas Neo4j para el Sistema RAG

## 📊 Consultas Básicas

### 1. Estadísticas Generales
```cypher
// Ver resumen del sistema
MATCH (d:Document) 
WITH count(d) as docs
MATCH (c:Chunk) 
WITH docs, count(c) as chunks
MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk)
RETURN docs as "Total Documentos",
       chunks as "Total Chunks",
       avg(size(c.content)) as "Tamaño Promedio Chunk"
```

### 2. Listar Documentos
```cypher
// Ver todos los documentos ingresados
MATCH (d:Document)
RETURN d.filename as "Archivo",
       d.created_at as "Fecha Ingreso",
       d.total_chunks as "Chunks",
       d.file_size as "Tamaño",
       d.id as "Document ID"
ORDER BY d.created_at DESC
```

### 3. Ver Contenido de Chunks
```cypher
// Ver primeros chunks de un documento
MATCH (d:Document {filename: "Guia_Fundamentos_Python_21pages.pdf"})-[:HAS_CHUNK]->(c:Chunk)
RETURN c.chunk_index as "Índice",
       substring(c.content, 0, 300) + "..." as "Contenido",
       size(c.content) as "Caracteres"
ORDER BY c.chunk_index
LIMIT 10
```

## 🔎 Búsquedas de Contenido

### 4. Buscar por Palabra Clave
```cypher
// Buscar chunks que contengan una palabra
MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk)
WHERE toLower(c.content) CONTAINS toLower("python")
RETURN d.filename as "Documento",
       c.chunk_index as "Chunk",
       substring(c.content, 0, 200) + "..." as "Contexto"
LIMIT 10
```

### 5. Buscar por Múltiples Palabras
```cypher
// Buscar chunks con múltiples términos
MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk)
WHERE toLower(c.content) CONTAINS toLower("función") 
  AND toLower(c.content) CONTAINS toLower("python")
RETURN d.filename as "Documento",
       c.chunk_index as "Chunk",
       substring(c.content, 0, 300) + "..." as "Contexto"
LIMIT 10
```

## 📈 Análisis de Datos

### 6. Distribución de Chunks por Documento
```cypher
// Ver cuántos chunks tiene cada documento
MATCH (d:Document)
OPTIONAL MATCH (d)-[:HAS_CHUNK]->(c:Chunk)
RETURN d.filename as "Documento",
       count(c) as "Número de Chunks",
       d.file_size as "Tamaño Original"
ORDER BY count(c) DESC
```

### 7. Chunks más Largos
```cypher
// Encontrar los chunks con más contenido
MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk)
WITH d, c, size(c.content) as chunk_size
ORDER BY chunk_size DESC
LIMIT 5
RETURN d.filename as "Documento",
       c.chunk_index as "Índice",
       chunk_size as "Caracteres",
       substring(c.content, 0, 150) + "..." as "Inicio"
```

## 🧹 Consultas de Mantenimiento

### 8. Verificar Integridad
```cypher
// Verificar que todos los chunks tienen documento padre
MATCH (c:Chunk)
WHERE NOT (c)<-[:HAS_CHUNK]-(:Document)
RETURN count(c) as "Chunks Huérfanos"
```

### 9. Ver Metadatos de Embeddings
```cypher
// Ver información de embeddings (si están almacenados)
MATCH (c:Chunk)
WHERE exists(c.embedding)
RETURN c.id as "Chunk ID",
       c.chunk_index as "Índice",
       size(c.embedding) as "Dimensión Embedding"
LIMIT 5
```

### 10. Eliminar un Documento (¡CUIDADO!)
```cypher
// Eliminar documento y sus chunks
MATCH (d:Document {filename: "nombre_archivo.pdf"})
OPTIONAL MATCH (d)-[:HAS_CHUNK]->(c:Chunk)
DETACH DELETE d, c
```

## 🔧 Consultas Avanzadas

### 11. Búsqueda con Contexto
```cypher
// Buscar y mostrar chunks anteriores y posteriores
MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk)
WHERE toLower(c.content) CONTAINS toLower("variables")
WITH d, c
OPTIONAL MATCH (d)-[:HAS_CHUNK]->(prev:Chunk)
WHERE prev.chunk_index = c.chunk_index - 1
OPTIONAL MATCH (d)-[:HAS_CHUNK]->(next:Chunk)
WHERE next.chunk_index = c.chunk_index + 1
RETURN d.filename as "Documento",
       c.chunk_index as "Chunk Principal",
       substring(prev.content, -100, 100) as "...Contexto Anterior",
       substring(c.content, 0, 200) as "Contenido Principal",
       substring(next.content, 0, 100) + "..." as "Contexto Siguiente..."
LIMIT 5
```

### 12. Estadísticas por Fecha
```cypher
// Ver ingesta de documentos por fecha
MATCH (d:Document)
RETURN date(d.created_at) as "Fecha",
       count(d) as "Documentos Ingresados",
       sum(d.total_chunks) as "Total Chunks"
ORDER BY date(d.created_at) DESC
```

## 💡 Tips para Neo4j Browser

1. **Límite de resultados**: Por defecto Neo4j Browser limita a 1000 nodos
2. **Visualización**: Usa la vista de grafo para ver relaciones
3. **Exportar**: Puedes exportar resultados como CSV
4. **Favoritos**: Guarda tus consultas frecuentes con ⭐
5. **Multi-línea**: Usa Shift+Enter para consultas multilínea

## 🚀 Consulta Rápida de Verificación

```cypher
// Verificación rápida del sistema
CALL {
    MATCH (d:Document) RETURN count(d) as docs
} 
CALL {
    MATCH (c:Chunk) RETURN count(c) as chunks
}
RETURN 
    docs as "📄 Documentos",
    chunks as "📦 Chunks",
    CASE 
        WHEN docs > 0 THEN "✅ Sistema con datos"
        ELSE "⚠️ Sistema vacío"
    END as "Estado"
```










