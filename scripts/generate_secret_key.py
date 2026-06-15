#!/usr/bin/env python3
"""Generate a secure SECRET_KEY for the application."""

import secrets
import uuid
import sys


def generate_secret_keys():
    """Generate different types of secret keys."""
    print("🔐 SECRET_KEY Generator")
    print("=" * 50)
    print("\nOpciones de SECRET_KEY seguras:\n")
    
    # Method 1: URL-safe token
    key1 = secrets.token_urlsafe(32)
    print(f"1. Token URL-safe (Recomendado):")
    print(f"   {key1}")
    
    # Method 2: Hex token
    key2 = secrets.token_hex(32)
    print(f"\n2. Token Hexadecimal:")
    print(f"   {key2}")
    
    # Method 3: UUID based
    key3 = str(uuid.uuid4()).replace('-', '') + secrets.token_hex(8)
    print(f"\n3. UUID + Random:")
    print(f"   {key3}")
    
    print("\n" + "=" * 50)
    print("\n💡 Cómo usar:")
    print("1. Copia uno de los valores anteriores")
    print("2. Abre tu archivo .env")
    print("3. Reemplaza 'your-secret-key-here-change-in-production' con el valor copiado")
    print("\n⚠️  IMPORTANTE:")
    print("- NUNCA compartas tu SECRET_KEY")
    print("- NUNCA la subas a Git")
    print("- Usa una diferente para producción")
    print("- Guárdala en un lugar seguro")


if __name__ == "__main__":
    generate_secret_keys()
