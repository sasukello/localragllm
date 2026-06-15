#!/usr/bin/env python3
"""Setup development environment with proper dependency installation."""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - Success")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"❌ {description} - Failed")
            if result.stderr:
                print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} - Exception: {str(e)}")
        return False
    return True


def main():
    """Setup the development environment."""
    print("🚀 Setting up Local LLM RAG Environment")
    print("=" * 60)
    
    # Check Python version
    python_version = sys.version_info
    print(f"\n🐍 Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 10):
        print("❌ Python 3.10+ is required")
        sys.exit(1)
    
    # Upgrade pip
    if not run_command(
        f"{sys.executable} -m pip install --upgrade pip",
        "Upgrading pip"
    ):
        print("\n⚠️  Failed to upgrade pip, continuing anyway...")
    
    # Install core dependencies first
    print("\n📋 Installing core dependencies...")
    core_deps = [
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.1.0"
    ]
    
    for dep in core_deps:
        if not run_command(
            f"{sys.executable} -m pip install '{dep}'",
            f"Installing {dep}"
        ):
            print(f"Failed to install {dep}")
            sys.exit(1)
    
    # Install LangChain dependencies
    print("\n🔗 Installing LangChain dependencies...")
    langchain_deps = [
        "langchain>=0.3.7",
        "langchain-community>=0.3.7"
    ]
    
    for dep in langchain_deps:
        if not run_command(
            f"{sys.executable} -m pip install '{dep}'",
            f"Installing {dep}"
        ):
            print(f"Failed to install {dep}")
            sys.exit(1)
    
    # Install remaining dependencies
    print("\n📚 Installing remaining dependencies from requirements.txt...")
    
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    requirements_file = project_root / "requirements.txt"
    
    if requirements_file.exists():
        if not run_command(
            f"{sys.executable} -m pip install -r '{requirements_file}'",
            "Installing all requirements"
        ):
            print("\n⚠️  Some dependencies failed to install")
            print("You can try installing them individually")
    else:
        print(f"❌ requirements.txt not found at {requirements_file}")
        sys.exit(1)
    
    # Create .env file if it doesn't exist
    env_example = project_root / "env.example"
    env_file = project_root / ".env"
    
    if not env_file.exists() and env_example.exists():
        print("\n📝 Creating .env file from env.example...")
        import shutil
        shutil.copy(env_example, env_file)
        print("✅ .env file created. Please edit it with your configuration.")
    
    # Final instructions
    print("\n" + "=" * 60)
    print("✨ Setup completed!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your configuration")
    print("2. Run: docker-compose up -d")
    print("3. Run: ollama pull gpt-oss:20b")
    print("4. Run: ollama pull nomic-embed-text")
    print("5. Run: python scripts/init_db.py")
    print("6. Run: python run.py")
    
    print("\n💡 If you encounter issues:")
    print("- Try: pip install --upgrade pip setuptools wheel")
    print("- For M1/M2 Macs: pip install --no-binary :all: <package>")
    print("- Check: python scripts/check_resources.py")


if __name__ == "__main__":
    main()
