#!/bin/bash
set -e

echo "========================================="
echo "WiFi Management System Setup"
echo "========================================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Python $PYTHON_VERSION found"

# Install backend dependencies
echo ""
echo "Installing backend dependencies..."
cd backend
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Backend dependencies installed"

# Create .env if not exists
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env 2>/dev/null || echo "No .env.example found"
    echo "⚠️  Please edit backend/.env with your configuration"
else
    echo "✓ .env file exists"
fi

# Initialize database
echo ""
echo "Initializing database..."
python3 << 'PYEOF'
import os
os.environ['FLASK_ENV'] = 'development'

from app import create_app, db
from app.models import Admin, WifiPlan

app = create_app('development')
with app.app_context():
    db.create_all()
    print("✓ Database tables created")
    
    # Check if admin exists
    existing_admin = Admin.query.filter_by(email='admin@example.com').first()
    if not existing_admin:
        admin = Admin(email='admin@example.com', full_name='System Administrator')
        admin.set_password('admin123')
        db.session.add(admin)
        print("✓ Created default admin (email: admin@example.com, password: admin123)")
    else:
        print("✓ Admin account already exists")
    
    # Check if plans exist
    existing_plans = WifiPlan.query.first()
    if not existing_plans:
        plans = [
            WifiPlan(name='Daily 500MB', price=50, duration_days=1, bandwidth_limit=500),
            WifiPlan(name='Weekly 2GB', price=150, duration_days=7, bandwidth_limit=2048),
            WifiPlan(name='Monthly 5GB', price=300, duration_days=30, bandwidth_limit=5120)
        ]
        for plan in plans:
            db.session.add(plan)
        print("✓ Created sample WiFi plans")
    else:
        print("✓ WiFi plans already exist")
    
    db.session.commit()

print("")
print("========================================")
print("✓ Setup completed successfully!")
print("========================================")
print("")
print("Next steps:")
print("1. Edit backend/.env with your settings")
print("2. Start backend: python run.py")
print("3. Start RADIUS: python ../radius/radius_server.py")
print("4. Configure MikroTik RADIUS client")
print("")
print("Access admin panel: http://localhost:5000")
print("Default login: admin@example.com / admin123")
print("")
PYEOF

cd ..
