#!/usr/bin/env python3
"""
Simple Neo4j Prometheus Exporter
Expone métricas de Neo4j en formato Prometheus
"""

import os
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from neo4j import GraphDatabase
import threading

# Configuración
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://neo4j:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")
EXPORTER_PORT = int(os.getenv("EXPORTER_PORT", "9400"))

# Métricas globales
metrics = {
    "neo4j_up": 0,
    "neo4j_documents_total": 0,
    "neo4j_chunks_total": 0,
    "neo4j_connections_active": 0,
    "neo4j_database_size_bytes": 0
}

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/metrics':
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; version=0.0.4')
            self.end_headers()
            
            # Generar métricas en formato Prometheus
            output = []
            
            # Neo4j status
            output.append("# HELP neo4j_up Neo4j database status (1 = up, 0 = down)")
            output.append("# TYPE neo4j_up gauge")
            output.append(f"neo4j_up {metrics['neo4j_up']}")
            
            # Documents count
            output.append("# HELP neo4j_documents_total Total number of documents in Neo4j")
            output.append("# TYPE neo4j_documents_total gauge")
            output.append(f"neo4j_documents_total {metrics['neo4j_documents_total']}")
            
            # Chunks count
            output.append("# HELP neo4j_chunks_total Total number of chunks in Neo4j")
            output.append("# TYPE neo4j_chunks_total gauge")
            output.append(f"neo4j_chunks_total {metrics['neo4j_chunks_total']}")
            
            # Connections
            output.append("# HELP neo4j_connections_active Active connections to Neo4j")
            output.append("# TYPE neo4j_connections_active gauge")
            output.append(f"neo4j_connections_active {metrics['neo4j_connections_active']}")
            
            # Database size
            output.append("# HELP neo4j_database_size_bytes Database size in bytes")
            output.append("# TYPE neo4j_database_size_bytes gauge")
            output.append(f"neo4j_database_size_bytes {metrics['neo4j_database_size_bytes']}")
            
            self.wfile.write('\n'.join(output).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Silenciar logs de cada request
        pass

def update_metrics():
    """Actualizar métricas consultando Neo4j"""
    global metrics
    
    while True:
        try:
            driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
            
            # Verificar conexión
            driver.verify_connectivity()
            metrics["neo4j_up"] = 1
            
            with driver.session() as session:
                # Contar documentos
                result = session.run("MATCH (d:Document) RETURN count(d) as count")
                metrics["neo4j_documents_total"] = result.single()["count"]
                
                # Contar chunks
                result = session.run("MATCH (c:Chunk) RETURN count(c) as count")
                metrics["neo4j_chunks_total"] = result.single()["count"]
                
                # Obtener métricas del sistema
                result = session.run("CALL dbms.listConnections() YIELD connectionId RETURN count(connectionId) as count")
                metrics["neo4j_connections_active"] = result.single()["count"]
                
            driver.close()
            
        except Exception as e:
            print(f"Error updating metrics: {e}")
            metrics["neo4j_up"] = 0
        
        # Actualizar cada 30 segundos
        time.sleep(30)

def main():
    print(f"Starting Neo4j Prometheus Exporter on port {EXPORTER_PORT}")
    
    # Iniciar thread de actualización de métricas
    metrics_thread = threading.Thread(target=update_metrics, daemon=True)
    metrics_thread.start()
    
    # Iniciar servidor HTTP
    server = HTTPServer(('0.0.0.0', EXPORTER_PORT), MetricsHandler)
    print(f"Serving metrics at http://0.0.0.0:{EXPORTER_PORT}/metrics")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.shutdown()

if __name__ == "__main__":
    main()








