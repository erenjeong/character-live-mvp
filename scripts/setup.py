#!/usr/bin/env python
"""
Setup script to initialize the development environment
"""

import os
import sys
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_command(command):
    """Check if a command is available"""
    try:
        subprocess.run([command, "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def main():
    print("🚀 Character Live MVP - Development Setup")
    print("-" * 50)
    
    # Check requirements
    print("\n📋 Checking requirements...")
    
    requirements = {
        "uv": check_command("uv"),
        "git": check_command("git"),
        "docker": check_command("docker"),
        "redis-cli": check_command("redis-cli"),
        "mongosh": check_command("mongosh") or check_command("mongo"),
    }
    
    for cmd, available in requirements.items():
        status = "✅" if available else "❌"
        print(f"{status} {cmd}: {'Available' if available else 'Not found'}")
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("\n📝 Creating .env file from .env.example...")
        env_file.write_text(env_example.read_text())
        print("✅ .env file created. Please update it with your actual credentials.")
    
    # Install dependencies
    if requirements["uv"]:
        print("\n📦 Installing dependencies with uv...")
        subprocess.run(["uv", "sync", "--all-extras"], check=True)
        print("✅ Dependencies installed")
    else:
        print("\n⚠️  uv not found. Please install it: pip install uv")
    
    # Setup pre-commit hooks
    print("\n🔧 Setting up pre-commit hooks...")
    try:
        subprocess.run(["uv", "run", "pre-commit", "install"], check=True)
        print("✅ Pre-commit hooks installed")
    except subprocess.CalledProcessError:
        print("⚠️  Failed to install pre-commit hooks")
    
    # Docker services setup
    print("\n🐳 Docker services setup...")
    if requirements["docker"]:
        print("Run the following command to start MongoDB and Redis:")
        print("  docker-compose up -d")
    else:
        print("⚠️  Docker not found. Install Docker to run MongoDB and Redis locally.")
    
    print("\n✨ Setup complete!")
    print("\nNext steps:")
    print("1. Update .env file with your API keys and credentials")
    print("2. Start MongoDB and Redis (if using Docker)")
    print("3. Run the application: uv run python main.py")
    print("\nHappy coding! 🎉")


if __name__ == "__main__":
    main()