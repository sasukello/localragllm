# Local LLM RAG con Neo4j

Sistema de Retrieval-Augmented Generation (RAG) local usando Ollama y Neo4j como base de datos vectorial.

## 🚀 Características

- **LLM Local**: Utiliza GPT-OSS:20b a través de Ollama
- **Base de Datos Vectorial**: Neo4j para almacenamiento y búsqueda de embeddings
- **Procesamiento de PDFs**: Ingesta y procesamiento automático de documentos PDF
- **API REST**: Interfaz HTTP para consultas
- **Arquitectura Modular**: Código organizado y escalable

## 📋 Requisitos Previos

- Python 3.10+
- Docker y Docker Compose
- Ollama instalado localmente
- Neo4j 5.x+
- Mínimo 16GB RAM (recomendado 32GB para GPT-OSS:20b)

## 🛠️ Instalación

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd Local_LLM_RAG
```

### 2. Configurar variables de entorno
```bash
cp env.example .env
# Editar .env con tus configuraciones
```

### 3. Instalar Ollama y el modelo
```bash
# Instalar Ollama (si no está instalado)
curl -fsSL https://ollama.com/install.sh | sh

# Descargar el modelo mistral:7b
ollama pull mistral:7b
```

### 4. Levantar servicios con Docker
```bash
docker-compose up -d
```

### 5. Instalar dependencias de Python
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 6. Inicializar la base de datos
```bash
python scripts/init_db.py
```

### 7. Iniciar el sistema (Opción Rápida)
```bash
# Inicia todos los servicios automáticamente
./start_chat.sh

# Para detener todos los servicios
./stop_chat.sh
```

## 📁 Estructura del Proyecto

```
Local_LLM_RAG/
├── src/                    # Código fuente principal
│   ├── api/               # API REST endpoints
│   ├── core/              # Configuración y clases base
│   ├── ingestion/         # Procesamiento de PDFs
│   ├── embeddings/        # Generación de embeddings
│   ├── rag/               # Lógica RAG principal
│   └── utils/             # Utilidades generales
├── frontend/              # Interfaz web React
│   ├── src/              # Código fuente frontend
│   │   ├── components/   # Componentes React
│   │   └── services/     # Servicios API
│   └── public/           # Archivos estáticos
├── data/                  # Almacenamiento de datos
│   ├── raw_pdfs/          # PDFs originales
│   ├── processed/         # Documentos procesados
│   └── cache/             # Cache de embeddings
├── config/                # Archivos de configuración
├── scripts/               # Scripts de utilidad
├── tests/                 # Tests unitarios e integración
├── notebooks/             # Jupyter notebooks para experimentación
└── docs/                  # Documentación adicional
```

## 🚀 Uso Rápido

### Método 1: Inicio Automático (Recomendado)
```bash
# Inicia todo el sistema con un comando
./start_chat.sh

# Abre http://localhost:3001 en tu navegador
```

### Método 2: Inicio Manual

#### 1. Cargar documentos PDF
```bash
python scripts/ingest_pdfs.py --input-dir ./data/raw_pdfs
```

#### 2. Iniciar el servidor API
```bash
python -m src.api.main
```

#### 3. Realizar consultas

#### Opción A: Interfaz Web (Recomendado)
```bash
# En una nueva terminal
cd frontend
npm install
npm run dev
# Abre http://localhost:3001
```

#### Opción B: Línea de comandos
```bash
python scripts/test_rag.py -q "¿Cuál es el contenido principal del documento?"
```

#### Opción C: API REST
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Cuál es el contenido principal del documento?"}'
```

## 🔄 Monitor Automático de PDFs

### Activar el Monitor
```bash
# Iniciar monitor que detecta y procesa PDFs automáticamente
./start_pdf_monitor.sh
```

### Cómo Funciona
1. Coloca archivos PDF en `./data/raw_pdfs/`
2. El monitor los detectará y procesará automáticamente
3. Los PDFs procesados se mueven a `./data/processed_pdfs/`

### Características
- Detección en tiempo real de nuevos PDFs
- Procesamiento automático sin intervención
- Prevención de duplicados
- Registro de archivos procesados

Ver más detalles en [docs/pdf_auto_loader.md](docs/pdf_auto_loader.md)

## 🔧 Configuración

### Neo4j
- URL: `bolt://localhost:7687`
- Usuario: `neo4j`
- Contraseña: Configurar en `.env`

### Ollama
- Host: `http://localhost:11434`
- Modelo: `gpt-oss:20b`

## 📊 Monitoreo

- Neo4j Browser: http://localhost:7474
- API Docs: http://localhost:8000/docs

## 🧪 Testing

```bash
# Tests unitarios
pytest tests/unit

# Tests de integración
pytest tests/integration
```

## 🐛 Solución de Problemas

Si encuentras errores durante la instalación:

```bash
# Usa el script de configuración automática
python3 scripts/setup_environment.py

# O instala con requirements mínimos
pip install -r requirements-minimal.txt
```

Para más detalles, consulta [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## 🤝 Contribuir

1. Fork el proyecto
2. Crear una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abrir un Pull Request

## 📝 Licencia

Este proyecto está bajo la licencia MIT. Ver `LICENSE` para más detalles.
