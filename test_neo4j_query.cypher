// Consulta de ejemplo: Buscar información sobre tipos de datos en Python
MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk)
WHERE toLower(c.content) CONTAINS "tipos" 
   OR toLower(c.content) CONTAINS "int"
   OR toLower(c.content) CONTAINS "float"
   OR toLower(c.content) CONTAINS "string"
WITH d, c
ORDER BY c.chunk_index
LIMIT 5
RETURN 
    d.filename as "📄 Documento",
    c.chunk_index as "📍 Posición",
    CASE 
        WHEN size(c.content) > 200 
        THEN substring(c.content, 0, 200) + "..."
        ELSE c.content
    END as "📝 Contenido"
