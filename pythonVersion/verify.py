#!/usr/bin/env python3
"""
Installation Verification Script

Checks that all components are properly installed and configured.
Run this after setup.sh to verify the installation.
"""

import sys
import os
from pathlib import Path

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    """Print section header"""
    print(f"\n{BLUE}{'=' * 60}{RESET}")
    print(f"{BLUE}{text}{RESET}")
    print(f"{BLUE}{'=' * 60}{RESET}\n")

def check_pass(text):
    """Print success message"""
    print(f"{GREEN}✓ {text}{RESET}")

def check_fail(text):
    """Print failure message"""
    print(f"{RED}✗ {text}{RESET}")

def check_warn(text):
    """Print warning message"""
    print(f"{YELLOW}⚠ {text}{RESET}")

def check_python_version():
    """Check Python version"""
    print_header("Python Version Check")
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major >= 3 and version.minor >= 9:
        check_pass(f"Python version: {version_str}")
        return True
    else:
        check_fail(f"Python version: {version_str} (requires 3.9+)")
        return False

def check_dependencies():
    """Check required Python packages"""
    print_header("Dependency Check")
    
    required_packages = [
        'flask',
        'sqlalchemy',
        'requests',
        'PyPDF2',
        'docx',
        'flask_cors',
        'flask_limiter',
        'flask_talisman',
        'marshmallow',
        'dotenv',
    ]
    
    all_ok = True
    for package in required_packages:
        try:
            __import__(package)
            check_pass(f"{package} installed")
        except ImportError:
            check_fail(f"{package} not installed")
            all_ok = False
    
    return all_ok

def check_directory_structure():
    """Check required directories exist"""
    print_header("Directory Structure Check")
    
    base_dir = Path(__file__).parent
    required_dirs = [
        'config',
        'src',
        'src/routes',
        'src/services',
        'src/db',
        'src/middleware',
        'src/utils',
        'public',
        'data',
        'logs',
        'uploads',
    ]
    
    all_ok = True
    for dir_path in required_dirs:
        full_path = base_dir / dir_path
        if full_path.exists():
            check_pass(f"{dir_path}/ exists")
        else:
            check_fail(f"{dir_path}/ missing")
            all_ok = False
    
    return all_ok

def check_configuration():
    """Check configuration files"""
    print_header("Configuration Check")
    
    base_dir = Path(__file__).parent
    required_files = [
        'app.py',
        'manage.py',
        'requirements.txt',
        '.env',
        'config/settings.py',
    ]
    
    all_ok = True
    for file_path in required_files:
        full_path = base_dir / file_path
        if full_path.exists():
            check_pass(f"{file_path} exists")
        else:
            if file_path == '.env':
                check_warn(f"{file_path} missing (copy from .env.example)")
            else:
                check_fail(f"{file_path} missing")
                all_ok = False
    
    return all_ok

def check_database():
    """Check database initialization"""
    print_header("Database Check")
    
    try:
        from src.db import init_database, get_db_session
        
        # Try to initialize database
        init_database()
        check_pass("Database initialized")
        
        # Try to get a session
        session = get_db_session()
        session.close()
        check_pass("Database connection successful")
        
        return True
    except Exception as e:
        check_fail(f"Database error: {str(e)}")
        return False

def check_vector_store():
    """Check vector store initialization"""
    print_header("Vector Store Check")
    
    try:
        from src.services import init_vector_store, get_vector_store
        
        # Initialize vector store
        init_vector_store()
        check_pass("Vector store initialized")
        
        # Check rules loaded
        store = get_vector_store()
        docs = store.get_all_documents()
        check_pass(f"Loaded {len(docs)} GSA rules")
        
        return True
    except Exception as e:
        check_fail(f"Vector store error: {str(e)}")
        return False

def check_ollama():
    """Check Ollama service"""
    print_header("Ollama Service Check")
    
    try:
        import requests
        from config.settings import Config
        
        # Try to connect to Ollama
        response = requests.get(
            f"{Config.OLLAMA_BASE_URL}/api/tags",
            timeout=5
        )
        
        if response.status_code == 200:
            check_pass("Ollama service is running")
            
            # Check if model is available
            data = response.json()
            models = [m.get('name', '') for m in data.get('models', [])]
            
            if any(Config.OLLAMA_MODEL in name for name in models):
                check_pass(f"Model {Config.OLLAMA_MODEL} is available")
                return True
            else:
                check_warn(f"Model {Config.OLLAMA_MODEL} not found")
                print(f"  Run: ollama pull {Config.OLLAMA_MODEL}")
                return False
        else:
            check_fail("Ollama service returned error")
            return False
            
    except Exception as e:
        check_fail(f"Cannot connect to Ollama: {str(e)}")
        print("  Run: ollama serve")
        return False

def main():
    """Run all checks"""
    print(f"\n{BLUE}╔{'═' * 58}╗{RESET}")
    print(f"{BLUE}║  GetGSA Python - Installation Verification             ║{RESET}")
    print(f"{BLUE}╚{'═' * 58}╝{RESET}")
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Directory Structure': check_directory_structure(),
        'Configuration': check_configuration(),
        'Database': check_database(),
        'Vector Store': check_vector_store(),
        'Ollama Service': check_ollama(),
    }
    
    # Summary
    print_header("Summary")
    
    passed = sum(results.values())
    total = len(results)
    
    for check, result in results.items():
        status = f"{GREEN}✓{RESET}" if result else f"{RED}✗{RESET}"
        print(f"{status} {check}")
    
    print(f"\n{BLUE}{'─' * 60}{RESET}")
    
    if passed == total:
        print(f"{GREEN}✓ All checks passed! ({passed}/{total}){RESET}")
        print(f"\n{GREEN}Ready to start the application!{RESET}")
        print(f"\nRun: {BLUE}./start.sh{RESET} or {BLUE}python app.py{RESET}")
        return 0
    else:
        print(f"{YELLOW}⚠ {passed}/{total} checks passed{RESET}")
        print(f"\n{YELLOW}Please fix the issues above before starting.{RESET}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
