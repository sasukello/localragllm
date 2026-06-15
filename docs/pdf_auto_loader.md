# 🔄 Monitor Automático de PDFs

## ¿Qué es?

El monitor automático de PDFs es una funcionalidad que detecta cuando colocas un nuevo archivo PDF en la carpeta `data/raw_pdfs` y lo procesa automáticamente sin intervención manual.

## 🚀 Cómo Usar

### 1. Iniciar el Monitor

```bash
./start_pdf_monitor.sh
```

O manualmente:
```bash
source venv/bin/activate
python scripts/pdf_watcher.py
```

### 2. Agregar PDFs

Simplemente copia o mueve archivos PDF a:
```
./data/raw_pdfs/
```

El monitor detectará automáticamente el nuevo archivo y:
1. Lo procesará
2. Extraerá el texto
3. Creará chunks
4. Los almacenará en Neo4j
5. Moverá el PDF a `data/processed_pdfs/`

## 📁 Estructura de Carpetas

```
data/
├── raw_pdfs/          # 👈 Coloca PDFs aquí
├── processed_pdfs/    # PDFs ya procesados se mueven aquí
├── processed/         # Metadatos de procesamiento
└── cache/            # Cache de embeddings
```

## 🔍 Características

### Detección Automática
- Detecta nuevos archivos en tiempo real
- Procesa archivos movidos o copiados
- Evita reprocesar archivos ya procesados

### Gestión de Archivos
- Mueve PDFs procesados a carpeta separada
- Mantiene registro de archivos procesados
- Previene duplicados

### Monitoreo en Tiempo Real
- Muestra estado del procesamiento
- Registra cantidad de chunks creados
- Indica errores si ocurren

## 📊 Logs del Monitor

Durante la ejecución verás:

```
🔄 PDF Watcher - Sistema de Carga Automática
===========================================================
✅ Ollama está activo
✅ Neo4j está activo

📂 Monitoreando carpeta: ./data/raw_pdfs
💡 Coloca archivos PDF en esta carpeta para procesarlos automáticamente

============================================================
🆕 Nuevo PDF detectado: documento.pdf
📏 Tamaño: 2.34 MB
🚀 Iniciando procesamiento de documento.pdf...
✅ documento.pdf procesado exitosamente!
📁 Movido a: data/processed_pdfs/documento.pdf
📊 Total chunks created: 45
============================================================
```

## ⚙️ Configuración

El monitor usa la configuración estándar del sistema:
- Tamaño de chunk: 1000 caracteres
- Overlap: 200 caracteres
- Modelo de embeddings: nomic-embed-text

## 🛑 Detener el Monitor

Presiona `Ctrl+C` para detener el monitor gracefully.

## 🔧 Solución de Problemas

### "PDF ya fue procesado"
El archivo ya existe en el registro. Si necesitas reprocesarlo:
1. Elimina el archivo de `data/processed_pdfs/`
2. Edita o elimina `data/.processed_pdfs.json`

### "Error procesando PDF"
Verifica que:
- El archivo es un PDF válido
- No está corrupto
- Tiene contenido de texto (no solo imágenes)

### "Neo4j no está disponible"
Asegúrate de que Docker esté ejecutándose:
```bash
docker compose up -d
```

## 📝 Procesamiento Manual

Si prefieres procesar manualmente:
```bash
python scripts/ingest_pdfs.py --input-dir ./data/raw_pdfs
```

O un archivo específico:
```bash
python scripts/ingest_pdfs.py --input-dir ./data/raw_pdfs --file documento.pdf
```

## 🔍 Verificar PDFs Procesados

### En Neo4j Browser
```cypher
MATCH (d:Document)
RETURN d.filename, d.created_at, d.total_chunks
ORDER BY d.created_at DESC
```

### Desde el Chat
Abre http://localhost:3001 y pregunta sobre el contenido de los PDFs.

## 💡 Tips

1. **Procesamiento por lotes**: Puedes copiar múltiples PDFs a la vez
2. **Nombres descriptivos**: Usa nombres de archivo claros
3. **Tamaño óptimo**: PDFs < 50MB se procesan más rápido
4. **Verificación**: Revisa `data/processed_pdfs/` para confirmar








