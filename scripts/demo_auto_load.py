#!/usr/bin/env python3
"""
Demostración del Monitor Automático de PDFs
"""

import time
import shutil
from pathlib import Path
import requests

def download_sample_pdf():
    """Descarga un PDF de ejemplo"""
    print("📥 Descargando PDF de ejemplo...")
    
    # URL de un PDF público de ejemplo
    url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            # Guardar en directorio temporal
            temp_pdf = Path("./temp_dummy.pdf")
            temp_pdf.write_bytes(response.content)
            print("✅ PDF descargado")
            return temp_pdf
        else:
            print("❌ No se pudo descargar el PDF")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def main():
    """Demostración del monitor automático"""
    print("\n🎯 DEMOSTRACIÓN: Monitor Automático de PDFs")
    print("=" * 60)
    
    # Verificar que el monitor esté ejecutándose
    print("\n⚠️  IMPORTANTE: Asegúrate de que el monitor esté ejecutándose")
    print("   En otra terminal ejecuta: ./start_pdf_monitor.sh")
    input("\nPresiona Enter cuando el monitor esté activo...")
    
    # Crear carpetas si no existen
    raw_pdfs = Path("./data/raw_pdfs")
    raw_pdfs.mkdir(parents=True, exist_ok=True)
    
    print("\n📂 Carpeta monitoreada:", raw_pdfs.absolute())
    
    # Descargar PDF de ejemplo
    temp_pdf = download_sample_pdf()
    if not temp_pdf:
        print("\n❌ No se pudo continuar con la demostración")
        return
    
    print("\n🚀 Simulando carga de PDF...")
    print("   Observa la terminal del monitor para ver el procesamiento")
    
    # Simular delay como si el usuario estuviera copiando el archivo
    time.sleep(2)
    
    # Copiar el PDF a la carpeta monitoreada
    dest_path = raw_pdfs / "documento_demo.pdf"
    print(f"\n📄 Copiando PDF a: {dest_path}")
    shutil.copy2(temp_pdf, dest_path)
    
    print("\n✅ PDF copiado a la carpeta monitoreada")
    print("   El monitor debería detectarlo y procesarlo automáticamente")
    
    # Limpiar
    temp_pdf.unlink()
    
    print("\n💡 Observa en la terminal del monitor:")
    print("   - Detección del nuevo archivo")
    print("   - Procesamiento del PDF")
    print("   - Creación de chunks")
    print("   - Movimiento a carpeta de procesados")
    
    print("\n🎉 Demostración completada!")
    print("   Puedes verificar el resultado en Neo4j o usando el chat")

if __name__ == "__main__":
    main()








