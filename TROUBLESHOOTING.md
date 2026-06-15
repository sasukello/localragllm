# 🔧 Solución de Problemas - Local LLM RAG

## 🚀 Diagnóstico Rápido

Si tienes problemas, ejecuta primero:
```bash
python3 scripts/quick_fix.py
```

## 🐛 Errores Comunes de Instalación

### 1. Error con langchain-community

**Problema:**
```
ERROR: No matching distribution found for langchain-community==0.1.0
```

**Solución:**
```bash
# Opción 1: Usa el script de setup
python3 scripts/setup_environment.py

# Opción 2: Instala manualmente con versiones correctas
pip install langchain>=0.3.7
pip install langchain-community>=0.3.7

# Opción 3: Usa requirements minimal
pip install -r requirements-minimal.txt
```

### 2. Error de compatibilidad de Python

**Problema:**
```
ERROR: Package requires Python 3.10+
```

**Solución:**
```bash
# Verifica tu versión de Python
python3 --version

# Si es menor a 3.10, actualiza Python
# macOS con Homebrew:
brew install python@3.11

# Ubuntu/Debian:
sudo apt update
sudo apt install python3.11
```

### 3. Error de compilación en M1/M2 Mac

**Problema:**
```
error: Microsoft Visual C++ 14.0 or greater is required
```

**Solución:**
```bash
# Para Macs con chip Apple Silicon
pip install --no-binary :all: --no-use-pep517 <package_name>

# O usa Rosetta
arch -x86_64 pip install -r requirements.txt
```

### 4. Error de memoria al instalar

**Problema:**
```
MemoryError o proceso killed
```

**Solución:**
```bash
# Instala paquetes uno por uno
pip install python-dotenv
pip install pydantic
pip install langchain
# etc...

# O usa --no-cache-dir
pip install --no-cache-dir -r requirements.txt
```

### 5. Error con Redis

**Problema:**
```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Solución:**
```bash
# Asegúrate de que Redis esté corriendo
docker-compose up -d redis

# O deshabilita el cache en .env
EMBEDDING_CACHE_ENABLED=False
```

### 6. Error con Neo4j

**Problema:**
```
neo4j.exceptions.ServiceUnavailable: Unable to connect to Neo4j
```

**Solución:**
```bash
# Verifica que Neo4j esté corriendo
docker-compose up -d neo4j

# Espera 30 segundos para que inicie
sleep 30

# Verifica la conexión
docker logs llm_rag_neo4j
```

### 7. Error de Pydantic "Extra inputs are not permitted"

**Problema:**
```
pydantic_core._pydantic_core.ValidationError: 48 validation errors for Settings
Extra inputs are not permitted
```

**Solución:**
Ya está corregido en el código. Si persiste:
```bash
# Asegúrate de tener el .env correcto
cp env.example .env

# O ejecuta el fix automático
python3 scripts/quick_fix.py
```

### 8. Error "ModuleNotFoundError: No module named 'loguru'"

**Problema:**
```
ModuleNotFoundError: No module named 'loguru'
```

**Solución:**
No estás usando el entorno virtual:
```bash
# Opción 1: Activa el entorno virtual
source venv/bin/activate
pip install -r requirements.txt

# Opción 2: Usa el Python del venv directamente
./venv/bin/python scripts/init_db.py
```

### 9. Error con Ollama

**Problema:**
```
ConnectionError: Error connecting to Ollama
```

**Solución:**
```bash
# Verifica que Ollama esté instalado
ollama --version

# Si no está instalado
curl -fsSL https://ollama.com/install.sh | sh

# Inicia Ollama
ollama serve

# En otra terminal, descarga los modelos
ollama pull gpt-oss:20b
ollama pull nomic-embed-text
```

## 📋 Comandos Útiles de Diagnóstico

### Verificar el sistema
```bash
# Recursos del sistema
python3 scripts/check_resources.py

# Versiones instaladas
pip list | grep -E "langchain|pydantic|ollama|neo4j"

# Verificar servicios Docker
docker-compose ps
```

### Limpiar e reinstalar
```bash
# Limpiar cache de pip
pip cache purge

# Desinstalar todo
pip freeze | xargs pip uninstall -y

# Reinstalar
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### Logs y debugging
```bash
# Ver logs de la API
tail -f logs/app.log

# Ver logs de Docker
docker-compose logs -f neo4j
docker-compose logs -f redis

# Modo debug
export DEBUG=True
python run.py
```

## 🆘 Si Nada Funciona

1. **Crea un issue en GitHub** con:
   - Tu sistema operativo y versión
   - Versión de Python (`python3 --version`)
   - El error completo
   - Qué comandos ejecutaste

2. **Alternativas:**
   - Usa Docker completo (próximamente)
   - Usa Google Colab con túnel ngrok
   - Prueba con WSL2 en Windows

3. **Configuración mínima:**
   ```bash
   # Usa modelos más pequeños
   ollama pull mistral:7b
   ollama pull all-minilm:latest
   
   # Actualiza .env
   OLLAMA_MODEL=mistral:7b
   OLLAMA_EMBEDDING_MODEL=all-minilm:latest
   ```

## 💡 Tips Adicionales

- Siempre usa un entorno virtual
- Mantén pip actualizado: `pip install --upgrade pip`
- En producción usa versiones fijas (==) en requirements.txt
- Para desarrollo usa versiones flexibles (>=)
- Revisa los logs antes de reportar un error

---

¿Aún tienes problemas? Abre un issue con los detalles del error.
