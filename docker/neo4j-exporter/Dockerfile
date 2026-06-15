FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias
RUN pip install --no-cache-dir neo4j

# Copiar script
COPY scripts/neo4j_exporter.py /app/

# Puerto por defecto
EXPOSE 9400

# Ejecutar el exportador
CMD ["python", "neo4j_exporter.py"]
