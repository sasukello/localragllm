#!/usr/bin/env python3
"""Check system resources and recommend model configuration."""

import psutil
import platform
import subprocess


def get_system_info():
    """Get system information."""
    # RAM info
    ram = psutil.virtual_memory()
    ram_total_gb = ram.total / (1024**3)
    ram_available_gb = ram.available / (1024**3)
    
    # CPU info
    cpu_count = psutil.cpu_count()
    
    # Disk info
    disk = psutil.disk_usage('/')
    disk_free_gb = disk.free / (1024**3)
    
    # System info
    system = platform.system()
    machine = platform.machine()
    
    return {
        "ram_total_gb": ram_total_gb,
        "ram_available_gb": ram_available_gb,
        "cpu_count": cpu_count,
        "disk_free_gb": disk_free_gb,
        "system": system,
        "machine": machine
    }


def check_ollama_installed():
    """Check if Ollama is installed."""
    try:
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False


def recommend_models(info):
    """Recommend models based on system resources."""
    ram_available = info["ram_available_gb"]
    
    recommendations = []
    
    # LLM recommendations
    if ram_available >= 45:
        recommendations.append({
            "type": "Premium",
            "llm": "gpt-oss:20b",
            "embedding": "nomic-embed-text",
            "description": "Mejor calidad, requiere ~45GB RAM"
        })
    
    if ram_available >= 16:
        recommendations.append({
            "type": "Alto Rendimiento",
            "llm": "llama2:13b",
            "embedding": "nomic-embed-text",
            "description": "Excelente calidad, requiere ~16GB RAM"
        })
    
    if ram_available >= 8:
        recommendations.append({
            "type": "Balanceado",
            "llm": "mistral:7b",
            "embedding": "nomic-embed-text",
            "description": "Buen balance calidad/recursos, requiere ~8GB RAM"
        })
    
    if ram_available >= 4:
        recommendations.append({
            "type": "Ligero",
            "llm": "phi:latest",
            "embedding": "all-minilm:latest",
            "description": "Para sistemas limitados, requiere ~4GB RAM"
        })
    
    if ram_available < 4:
        recommendations.append({
            "type": "Mínimo",
            "llm": "tinyllama:latest",
            "embedding": "all-minilm:latest",
            "description": "Configuración mínima, requiere ~2GB RAM"
        })
    
    return recommendations


def main():
    """Main function."""
    print("🔍 Verificación de Recursos del Sistema")
    print("=" * 60)
    
    # Get system info
    info = get_system_info()
    
    print("\n📊 INFORMACIÓN DEL SISTEMA")
    print("-" * 40)
    print(f"Sistema Operativo: {info['system']} ({info['machine']})")
    print(f"CPU Cores: {info['cpu_count']}")
    print(f"RAM Total: {info['ram_total_gb']:.1f} GB")
    print(f"RAM Disponible: {info['ram_available_gb']:.1f} GB")
    print(f"Espacio en Disco: {info['disk_free_gb']:.1f} GB")
    
    # Check Ollama
    print("\n🐋 OLLAMA")
    print("-" * 40)
    ollama_installed = check_ollama_installed()
    if ollama_installed:
        print("✅ Ollama está instalado")
    else:
        print("❌ Ollama NO está instalado")
        print("   Instalar con: curl -fsSL https://ollama.com/install.sh | sh")
    
    # Recommendations
    print("\n💡 RECOMENDACIONES DE MODELOS")
    print("-" * 40)
    
    recommendations = recommend_models(info)
    
    if not recommendations:
        print("⚠️  Recursos insuficientes para ejecutar modelos locales")
        print("   Considera usar APIs externas (OpenAI, Anthropic, etc.)")
    else:
        for i, rec in enumerate(recommendations):
            print(f"\n{i+1}. {rec['type'].upper()}")
            print(f"   LLM: {rec['llm']}")
            print(f"   Embeddings: {rec['embedding']}")
            print(f"   {rec['description']}")
            
            if i == 0:
                print("   ⭐ RECOMENDADO para tu sistema")
    
    # Installation commands
    if recommendations and ollama_installed:
        rec = recommendations[0]  # Best recommendation
        print("\n📥 COMANDOS DE INSTALACIÓN")
        print("-" * 40)
        print(f"ollama pull {rec['llm']}")
        print(f"ollama pull {rec['embedding']}")
        
        print("\n📝 CONFIGURACIÓN EN .env")
        print("-" * 40)
        print(f"OLLAMA_MODEL={rec['llm']}")
        print(f"OLLAMA_EMBEDDING_MODEL={rec['embedding']}")
    
    print("\n" + "=" * 60)
    print("✨ Verificación completada")


if __name__ == "__main__":
    main()
