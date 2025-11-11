# WiFi User Management System

A comprehensive WiFi user management platform integrating MikroTik OS for network management and Daraja API (M-Pesa) for payment processing.

## Features

✨ **Core Features**
- 👥 User authentication and management
- 💳 M-Pesa payment integration (Daraja API)
- 📊 Admin dashboard with statistics
- 🌐 Captive portal for user registration/login
- 📱 PPPoE/Hotspot integration with MikroTik
- 📡 RADIUS server for WiFi authentication
- 📈 Real-time traffic monitoring
- 🔐 JWT-based API security
- ⚡ Bandwidth limiting and plan management

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     WiFi Management System                  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Frontend   │  │   Backend    │  │   Database   │     │
│  │ (Bootstrap)  │  │    (Flask)   │  │  (SQLite)    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                  │                                 │
│         └──────────────────┴─────────────────────┐         │
│                                                   │         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────▼──────┐ │
│  │  MikroTik    │  │   Daraja     │  │  RADIUS Server  │ │
│  │  API Client  │  │  (M-Pesa)    │  │  (WiFi Auth)    │ │
│  └──────────────┘  └──────────────┘  └─────────────────┘ │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

**Backend:**
- Python 3.10+
- Flask 2.0+
- SQLAlchemy ORM
- SQLite/PostgreSQL
- JWT Authentication

**Frontend:**
- HTML5
- CSS3 (Bootstrap 5)
- JavaScript (ES6+)
- Chart.js for analytics

**Infrastructure:**
- Docker & Docker Compose
- Nginx (reverse proxy)
- RADIUS server

**APIs:**
- RESTful architecture
- M-Pesa STK Push (Daraja)
- MikroTik RouterOS API
- RADIUS protocol

## Project Structure

```
wifi-management-system/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models.py           # Database models
│   │   ├── auth.py             # JWT authentication
│   │   ├── services/
│   │   │   ├── mikrotik_service.py      # MikroTik API client
│   │   │   ├── daraja_service.py        # M-Pesa integration
│   │   │   ├── user_service.py          # User management
│   │   │   └── payment_service.py       # Payment orchestration
│   │   └── routes/
│   │       ├── auth.py         # Authentication endpoints
│   │       ├── plans.py        # WiFi plans management
│   │       ├── users.py        # User management
│   │       ├── payments.py     # Payment endpoints
│   │       ├── dashboard.py    # Analytics endpoints
│   │       └── captive_portal.py # Public endpoints
│   ├── config.py               # Configuration
│   ├── requirements.txt        # Python dependencies
│   ├── run.py                  # Application entry point
│   └── Dockerfile
│
├── frontend/
│   ├── pages/
│   │   ├── login.html          # Admin login
│   │   ├── dashboard.html      # Admin dashboard
│   │   └── captive-portal.html # User portal
│   ├── js/
│   │   ├── api-client.js       # API client
│   │   ├── dashboard.js        # Dashboard logic
│   │   └── captive-portal.js   # Portal logic
│   └── css/
│       └── style.css           # Styling
│
├── radius/
│   ├── radius_server.py        # RADIUS server
│   └── Dockerfile
│
├── docs/
│   ├── API.md                  # API documentation
│   └── DEPLOYMENT.md           # Deployment guide
│
├── docker-compose.yml          # Docker services
├── nginx.conf                  # Nginx configuration
└── README.md                   # This file
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.10+ (for local development)
- PostgreSQL 12+ (for production)
- MikroTik RouterOS device
- Daraja API credentials (from Safaricom)

### Local Development Setup

1. **Clone and setup:**
```bash
cd wifi-management-system/backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your credentials
```

3. **Initialize database:**
```bash
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

4. **Run Flask app:**
```bash
python run.py
```

5. **Access the system:**
- Admin Dashboard: http://localhost:5000/pages/dashboard.html
- Captive Portal: http://localhost:5000/pages/captive-portal.html
- API Docs: See `docs/API.md`

### Docker Deployment

1. **Create environment file:**
```bash
cat > .env << EOF
MIKROTIK_HOST=192.168.1.1
MIKROTIK_USER=admin
MIKROTIK_PASSWORD=your_password

DARAJA_CONSUMER_KEY=your_key
DARAJA_CONSUMER_SECRET=your_secret
DARAJA_BUSINESS_SHORTCODE=174379
DARAJA_PASSKEY=your_passkey
DARAJA_CALLBACK_URL=https://yourdomain.com/api/payments/callback

RADIUS_SECRET=your_radius_secret
EOF
```

2. **Start services:**
```bash
docker-compose up -d
```

3. **Initialize database:**
```bash
docker-compose exec flask_backend python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

4. **Create admin user:**
```bash
# Access the running container
docker-compose exec flask_backend python
>>> from app import create_app, db
>>> from app.models import Admin
>>> app = create_app()
>>> app.app_context().push()
>>> admin = Admin(email='admin@example.com', password='secure_password')
>>> db.session.add(admin)
>>> db.session.commit()
>>> exit()
```

## Configuration

### Environment Variables

```env
# Flask
FLASK_ENV=production
FLASK_APP=run.py
SECRET_KEY=your_secret_key_here

# Database
DATABASE_URL=sqlite:///wifi_management.db
# For PostgreSQL: postgresql://user:password@host:port/database

# MikroTik
MIKROTIK_HOST=192.168.1.1
MIKROTIK_USER=admin
MIKROTIK_PASSWORD=password

# Daraja (M-Pesa)
DARAJA_CONSUMER_KEY=your_key
DARAJA_CONSUMER_SECRET=your_secret
DARAJA_BUSINESS_SHORTCODE=174379
DARAJA_PASSKEY=your_passkey
DARAJA_CALLBACK_URL=https://yourdomain.com/api/payments/callback

# RADIUS
RADIUS_HOST=0.0.0.0
RADIUS_PORT=1812
RADIUS_SECRET=testing123

# CORS
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
```

## API Usage

### Authentication

1. **Register Admin:**
```bash
curl -X POST http://localhost:5000/api/auth/admin/register \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"secure"}'
```

2. **Login:**
```bash
curl -X POST http://localhost:5000/api/auth/admin/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"secure"}'
```

3. **Use Token:**
```bash
curl -X GET http://localhost:5000/api/users \
  -H "Authorization: Bearer YOUR_TOKEN"
```

See `docs/API.md` for complete API documentation.

## MikroTik Integration

### Setup RouterOS API

1. **Enable API on MikroTik:**
```
/ip service enable api
/ip service set api port=8728
```

2. **Create user for API:**
```
/user add name=wifi-admin group=full password=your_password
```

3. **Configure in application:**
```env
MIKROTIK_HOST=192.168.1.1
MIKROTIK_USER=wifi-admin
MIKROTIK_PASSWORD=your_password
```

### User Management via MikroTik

The system automatically:
- Creates PPP secrets for WiFi users
- Manages bandwidth limits
- Disables/enables users
- Tracks real-time traffic
- Enforces subscription expiry

## M-Pesa Integration

### Daraja Setup

1. **Get Daraja Credentials:**
   - Register at https://developer.safaricom.co.ke
   - Create an app
   - Get Consumer Key & Secret

2. **Configure STK Push:**
   - Set up callback URL in your app
   - Ensure callback endpoint is publicly accessible
   - Test with Sandbox environment first

3. **Payment Flow:**
```
User selects plan → Registration → Initiate Payment →
M-Pesa STK Prompt → User enters PIN → Payment Processed →
Webhook received → User activated
```

## RADIUS Configuration

### For MikroTik Hotspot

1. **Configure RADIUS in MikroTik:**
```
/ip hotspot
