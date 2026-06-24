#!/usr/bin/env python3
"""
Project Setup Script
Creates all necessary folders and __init__.py files for the backend project.
Run this script from the backend directory.
"""

import os
from pathlib import Path

# Define the folder structure
FOLDERS = [
    # Core app
    "app",
    "app/core",
    "app/api",
    "app/api/v1",
    "app/api/v1/auth",
    "app/api/v1/users",
    "app/api/v1/conversations",
    "app/api/v1/content",
    "app/api/v1/progress",
    "app/api/v1/gamification",
    "app/api/v1/payments",
    "app/api/v1/notifications",
    "app/api/v1/admin",
    # WebSocket
    "app/websocket",
    # Database
    "app/db",
    "app/db/models",
    "app/db/repositories",
    # Schemas
    "app/schemas",
    # Services
    "app/services",
    # AI
    "app/ai",
    "app/ai/interfaces",
    "app/ai/providers",
    "app/ai/providers/stt",
    "app/ai/providers/llm",
    "app/ai/providers/tts",
    "app/ai/providers/assessment",
    "app/ai/orchestration",
    "app/ai/orchestration/nodes",
    "app/ai/orchestration/edges",
    # Cache
    "app/cache",
    # Tasks
    "app/tasks",
    # Integrations
    "app/integrations",
    "app/integrations/storage",
    "app/integrations/email",
    "app/integrations/payment",
    "app/integrations/push",
    # Middleware
    "app/middleware",
    # Utils
    "app/utils",
    # Alembic
    "alembic",
    "alembic/versions",
    # Tests
    "tests",
    "tests/unit",
    "tests/unit/api",
    "tests/unit/services",
    "tests/unit/ai",
    "tests/integration",
    "tests/e2e",
    "tests/fixtures",
    # Scripts
    "scripts",
    # Docker
    "docker",
]

# Folders that should have __init__.py
PYTHON_PACKAGES = [
    "app",
    "app/core",
    "app/api",
    "app/api/v1",
    "app/api/v1/auth",
    "app/api/v1/users",
    "app/api/v1/conversations",
    "app/api/v1/content",
    "app/api/v1/progress",
    "app/api/v1/gamification",
    "app/api/v1/payments",
    "app/api/v1/notifications",
    "app/api/v1/admin",
    "app/websocket",
    "app/db",
    "app/db/models",
    "app/db/repositories",
    "app/schemas",
    "app/services",
    "app/ai",
    "app/ai/interfaces",
    "app/ai/providers",
    "app/ai/providers/stt",
    "app/ai/providers/llm",
    "app/ai/providers/tts",
    "app/ai/providers/assessment",
    "app/ai/orchestration",
    "app/ai/orchestration/nodes",
    "app/ai/orchestration/edges",
    "app/cache",
    "app/tasks",
    "app/integrations",
    "app/integrations/storage",
    "app/integrations/email",
    "app/integrations/payment",
    "app/integrations/push",
    "app/middleware",
    "app/utils",
    "tests",
    "tests/unit",
    "tests/unit/api",
    "tests/unit/services",
    "tests/unit/ai",
    "tests/integration",
    "tests/e2e",
    "tests/fixtures",
]


def create_folders():
    """Create all project folders."""
    print("Creating folder structure...")
    for folder in FOLDERS:
        path = Path(folder)
        path.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created: {folder}/")


def create_init_files():
    """Create __init__.py files in Python packages."""
    print("\nCreating __init__.py files...")
    for package in PYTHON_PACKAGES:
        init_file = Path(package) / "__init__.py"
        if not init_file.exists():
            init_file.touch()
            print(f"  ✓ Created: {init_file}")
        else:
            print(f"  - Exists: {init_file}")


def create_env_file():
    """Create .env file from .env.example if it doesn't exist."""
    env_example = Path(".env.example")
    env_file = Path(".env")

    if env_example.exists() and not env_file.exists():
        print("\nCreating .env file from .env.example...")
        env_file.write_text(env_example.read_text())
        print("  ✓ Created: .env")
        print("  ⚠ Remember to update .env with your actual values!")
    elif env_file.exists():
        print("\n  - .env already exists")


def main():
    """Main setup function."""
    print("=" * 50)
    print("Backend Project Setup")
    print("=" * 50)

    # Get the script's directory and go up one level to backend
    script_dir = Path(__file__).parent
    backend_dir = script_dir.parent

    # Change to backend directory
    os.chdir(backend_dir)
    print(f"\nWorking directory: {backend_dir}\n")

    create_folders()
    create_init_files()
    create_env_file()

    print("\n" + "=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print("\nNext steps:")
    print("  1. Create virtual environment: python -m venv venv")
    print("  2. Activate: .\\venv\\Scripts\\Activate.ps1 (PowerShell)")
    print("  3. Install deps: pip install -r requirements-dev.txt")
    print("  4. Start services: docker-compose up -d db redis")
    print("  5. Run migrations: alembic upgrade head")
    print("  6. Start server: uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()
