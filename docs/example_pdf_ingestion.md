# Ejemplo de Ingesta de PDFs

## 1. Agregar un PDF de prueba

Coloca cualquier PDF en el directorio `data/raw_pdfs/`. Por ejemplo:
- Manual técnico
- Documentación
- Libro
- Artículo académico

## 2. Ejecutar la ingesta

```bash
# Activar entorno virtual
source venv/bin/activate

# Procesar todos los PDFs del directorio
python scripts/ingest_pdfs.py --input-dir ./data/raw_pdfs

# O con opciones personalizadas
python scripts/ingest_pdfs.py \
    --input-dir ./data/raw_pdfs \
    --chunk-size 500 \
    --chunk-overlap 50 \
    --recursive
```

## 3. Lo que sucede internamente

### Paso 1: Extracción de texto
```python
# El PDF "manual_python.pdf" con 50 páginas
# Se convierte en un texto largo con todo el contenido
```

### Paso 2: División en chunks
```
Chunk 1: "Python es un lenguaje de programación..."  (500 chars)
Chunk 2: "...de alto nivel, interpretado y con..." (500 chars)
Chunk 3: "...tipado dinámico. Fue creado por..."   (500 chars)
```

### Paso 3: Generación de embeddings
```
Chunk 1 → [0.23, -0.45, 0.67, ...] (768 números)
Chunk 2 → [0.24, -0.43, 0.68, ...] (768 números)
Chunk 3 → [0.22, -0.46, 0.69, ...] (768 números)
```

### Paso 4: Almacenamiento en Neo4j
```cypher
CREATE (d:Document {filename: "manual_python.pdf", pages: 50})
CREATE (c1:Chunk {content: "Python es un...", embedding: [0.23, ...]})
CREATE (d)-[:HAS_CHUNK]->(c1)
```

## 4. Resultado

Ahora puedes hacer preguntas como:
- "¿Qué es Python?"
- "¿Cómo instalar Python?"
- "¿Cuáles son las características de Python?"

El sistema buscará en los chunks almacenados y usará los más relevantes para generar respuestas.


