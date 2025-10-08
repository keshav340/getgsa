#!/usr/bin/env python3
"""
Database Management Script

Provides commands for database operations:
- migrate: Create/update database schema
- seed: Seed vector store with GSA rules (optional, done automatically)
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.db import init_database
from src.services import init_vector_store
from src.utils.logger import logger


def migrate():
    """Create or update database schema"""
    try:
        logger.info("Running database migrations...")
        init_database()
        logger.info("✓ Database migrations completed successfully")
        return 0
    except Exception as e:
        logger.error(f"✗ Migration failed: {str(e)}")
        return 1


def seed():
    """Seed vector store with GSA rules"""
    try:
        logger.info("Seeding vector store with GSA rules...")
        init_vector_store()
        logger.info("✓ Vector store seeded successfully")
        return 0
    except Exception as e:
        logger.error(f"✗ Seeding failed: {str(e)}")
        return 1


def main():
    """Main entry point for management commands"""
    if len(sys.argv) < 2:
        print("Usage: python manage.py [command]")
        print("\nAvailable commands:")
        print("  migrate  - Create/update database schema")
        print("  seed     - Seed vector store with GSA rules")
        return 1
    
    command = sys.argv[1]
    
    commands = {
        'migrate': migrate,
        'seed': seed,
    }
    
    if command not in commands:
        print(f"Unknown command: {command}")
        print(f"Available commands: {', '.join(commands.keys())}")
        return 1
    
    return commands[command]()


if __name__ == '__main__':
    sys.exit(main())
