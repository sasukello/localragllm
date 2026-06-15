#!/usr/bin/env python3
"""Quick fix for common setup issues."""

import subprocess
import sys
import os
from pathlib import Path


def check_venv():
    """Check if running in virtual environment."""
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    
    if not in_venv:
        print("⚠️  No estás usando el entorno virtual")
        print("\n📝 Para activarlo, ejecuta:")
        print("   source venv/bin/activate")
        print("\nO ejecuta scripts con:")
        print("   ./venv/bin/python <script>")
        return False
    return True


def fix_imports():
    """Fix missing imports in source files."""
    fixes_applied = False
    
    # Fix cache.py
    cache_file = Path("src/utils/cache.py")
    if cache_file.exists():
        content = cache_file.read_text()
        if "from typing import List, Optional, Any" in content and "Dict" not in content.split("import")[1].split("\n")[0]:
            print("🔧 Corrigiendo imports en cache.py...")
            content = content.replace(
                "from typing import List, Optional, Any",
                "from typing import List, Optional, Any, Dict"
            )
            cache_file.write_text(content)
            fixes_applied = True
    
    # Fix embedding_generator.py
    embed_file = Path("src/embeddings/embedding_generator.py")
    if embed_file.exists():
        content = embed_file.read_text()
        if "from typing import List, Optional, Union" in content and "Dict" not in content.split("import")[1].split("\n")[0]:
            print("🔧 Corrigiendo imports en embedding_generator.py...")
            content = content.replace(
                "from typing import List, Optional, Union",
                "from typing import List, Optional, Union, Dict"
            )
            embed_file.write_text(content)
            fixes_applied = True
    
    return fixes_applied


def check_env_file():
    """Check if .env file exists."""
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if not env_file.exists() and env_example.exists():
        print("📝 Creando archivo .env desde env.example...")
        import shutil
        shutil.copy(env_example, env_file)
        print("✅ Archivo .env creado. Por favor, edítalo con tu configuración.")
        return True
    elif not env_file.exists():
        print("❌ No se encuentra el archivo .env ni env.example")
        return False
    return True


def check_dependencies():
    """Check if key dependencies are installed."""
    try:
        import loguru
        import pydantic
        import neo4j
        print("✅ Dependencias principales instaladas")
        return True
    except ImportError as e:
        print(f"❌ Falta instalar: {e.name}")
        print("\n📦 Ejecuta:")
        print("   pip install -r requirements.txt")
        return False


def main():
    """Run all checks and fixes."""
    print("🔍 Diagnóstico Rápido del Sistema")
    print("=" * 50)
    
    # Check virtual environment
    print("\n1️⃣ Verificando entorno virtual...")
    venv_ok = check_venv()
    
    # Check dependencies
    print("\n2️⃣ Verificando dependencias...")
    deps_ok = check_dependencies()
    
    # Check .env file
    print("\n3️⃣ Verificando archivo .env...")
    env_ok = check_env_file()
    
    # Fix imports
    print("\n4️⃣ Verificando imports...")
    fixes = fix_imports()
    if fixes:
        print("✅ Imports corregidos")
    else:
        print("✅ Imports correctos")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 RESUMEN")
    print("-" * 50)
    
    all_ok = venv_ok and deps_ok and env_ok
    
    if all_ok:
        print("✅ Todo está configurado correctamente")
        print("\n🚀 Puedes ejecutar:")
        print("   python scripts/init_db.py")
    else:
        print("⚠️  Hay problemas que resolver")
        if not venv_ok:
            print("\n1. Activa el entorno virtual:")
            print("   source venv/bin/activate")
        if not deps_ok:
            print("\n2. Instala las dependencias:")
            print("   pip install -r requirements.txt")
        if not env_ok:
            print("\n3. Configura el archivo .env")


if __name__ == "__main__":
    main()
