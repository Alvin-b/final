#!/usr/bin/env python3
"""Project validation script"""

import os
import sys
from pathlib import Path

RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def check_file(path, description):
    """Check if file exists"""
    if Path(path).exists():
        print(f"{GREEN}✓{RESET} {description}")
        return True
    else:
        print(f"{RED}✗{RESET} {description} - NOT FOUND")
        return False

def check_python_module(module_name):
    """Check if Python module is importable"""
    try:
        __import__(module_name)
        print(f"{GREEN}✓{RESET} {module_name}")
        return True
    except ImportError:
        print(f"{RED}✗{RESET} {module_name} - NOT INSTALLED")
        return False

def main():
    print("WiFi Management System - Project Validation")
    print("=" * 50)
    
    base_path = Path(__file__).parent
    os.chdir(base_path)
    
    all_ok = True
    
    print("\n📁 Backend Structure")
    print("-" * 50)
    backend_files = [
        ("backend/run.py", "Backend entry point"),
        ("backend/app/__init__.py", "Flask app initialization"),
        ("backend/app/config.py", "Configuration"),
        ("backend/app/models.py", "Database models"),
        ("backend/requirements.txt", "Python dependencies"),
    ]
    
    for path, desc in backend_files:
        all_ok &= check_file(path, desc)
    
    print("\n📂 Backend Routes")
    print("-" * 50)
    routes = [
        "auth.py", "users.py", "plans.py", "payments.py",
        "dashboard.py", "captive_portal.py", "accounting.py",
        "health.py", "hotspot.py"
    ]
    
    for route in routes:
        path = f"backend/app/routes/{route}"
        all_ok &= check_file(path, f"Route: {route}")
    
    print("\n⚙️  Backend Services")
    print("-" * 50)
    services = [
        "daraja_service.py", "mikrotik_service.py",
        "payment_service.py", "user_service.py"
    ]
    
    for service in services:
        path = f"backend/app/services/{service}"
        all_ok &= check_file(path, f"Service: {service}")
    
    print("\n🔴 RADIUS Server")
    print("-" * 50)
    all_ok &= check_file("radius/radius_server.py", "RADIUS server")
    all_ok &= check_file("radius/Dockerfile", "RADIUS Dockerfile")
    
    print("\n🐳 Docker Configuration")
    print("-" * 50)
    all_ok &= check_file("docker-compose.yml", "Docker Compose file")
    all_ok &= check_file("backend/Dockerfile", "Backend Dockerfile")
    
    print("\n📖 Documentation")
    print("-" * 50)
    all_ok &= check_file("IMPLEMENTATION_GUIDE.md", "Implementation guide")
    all_ok &= check_file("QUICKSTART.md", "Quick start guide")
    all_ok &= check_file("README.md", "README")
    
    print("\n🔧 Environment Files")
    print("-" * 50)
    all_ok &= check_file("backend/.env", "Backend .env")
    
    print("\n📦 Python Dependencies")
    print("-" * 50)
    deps = ["flask", "flask_sqlalchemy", "flask_jwt_extended", "requests", "python-dotenv"]
    
    for dep in deps:
        try:
            __import__(dep.replace("-", "_"))
            print(f"{GREEN}✓{RESET} {dep}")
        except ImportError:
            print(f"{RED}✗{RESET} {dep} - NOT INSTALLED")
            all_ok = False
    
    print("\n" + "=" * 50)
    if all_ok:
        print(f"{GREEN}✓ All checks passed!{RESET}")
        print("\nYou can now run:")
        print("  cd backend && python run.py")
        print("  cd radius && python radius_server.py")
        return 0
    else:
        print(f"{RED}✗ Some checks failed{RESET}")
        print("\nRun setup script:")
        print("  bash setup.sh")
        return 1

if __name__ == "__main__":
    sys.exit(main())
