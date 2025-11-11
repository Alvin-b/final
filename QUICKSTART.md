# Quick Start Guide

## 1. Install Dependencies

```bash
# Backend
cd backend
pip install -r requirements.txt

# RADIUS (same dependencies, but use separately)
pip install python-dotenv
```

## 2. Setup Environment

```bash
# Copy environment template
cp backend/.env.example backend/.env

# Edit backend/.env with your values
nano backend/.env
```

Key configurations:
- `DARAJA_CONSUMER_KEY`: From M-Pesa Daraja
- `DARAJA_CONSUMER_SECRET`: From M-Pesa Daraja
- `MIKROTIK_HOST`: Your MikroTik IP
- `RADIUS_SECRET`: Set to `radiussecret`

## 3. Initialize Database

```bash
cd backend
python -c "
from app import create_app, db
from app.models import Admin, WifiPlan
app = create_app('development')
with app.app_context():
    db.create_all()
    admin = Admin(email='admin@example.com', full_name='System Admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    plan = WifiPlan(name='Monthly 5GB', price=100, duration_days=30, bandwidth_limit=5120)
    db.session.add(plan)
    db.session.commit()
    print('✓ Database initialized with admin and sample plan')
"
```

## 4. Start Backend Service

```bash
cd backend
python run.py
```

Backend running at: http://localhost:5000

## 5. Start RADIUS Server (in new terminal)

```bash
cd radius
python radius_server.py
```

RADIUS running on:
- Auth: 0.0.0.0:1812
- Accounting: 0.0.0.0:1813

## 6. Configure MikroTik

SSH into your MikroTik:

```
/radius
add service=hotspot address=<your-backend-ip> secret=radiussecret

/ip/hotspot/user/profile/default/set authentication=radius
```

## 7. Test the System

### Login to Admin
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin123"
  }'
```

Save the token from response.

### Create Plan
```bash
TOKEN="your-token-here"
curl -X POST http://localhost:5000/api/plans \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Weekly 2GB",
    "price": 50,
    "duration_days": 7,
    "bandwidth_limit": 2048
  }'
```

### Initiate Payment
```bash
curl -X POST http://localhost:5000/api/payments/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "254712345678",
    "plan_id": "<plan-id-from-list>"
  }'
```

### Test RADIUS (local testing)
```bash
radtest testuser testpass localhost 1812 radiussecret
```

## 8. Verify Health

```bash
# API health
curl http://localhost:5000/api/health

# Database connectivity
curl http://localhost:5000/api/readiness

# Active sessions
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/hotspot/sessions
```

## Accessing APIs

### Admin Dashboard Data
```bash
TOKEN="your-token"

# Dashboard stats
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/dashboard

# List all users
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/users

# Usage report
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/accounting/summary
```

## Captive Portal

Users connecting to WiFi will be redirected to:
```
http://<backend-ip>:5000/captive
```

They can:
1. View available plans
2. Enter phone number
3. Initiate payment
4. Login with credentials after payment

## Troubleshooting

### RADIUS not responding
```bash
# Check if running
ps aux | grep radius_server

# Check firewall
sudo ufw allow 1812/udp
sudo ufw allow 1813/udp

# View logs
tail -f /var/log/radius.log (if configured)
```

### Payment callback not received
- Ensure callback URL is public: `DARAJA_CALLBACK_URL` in .env
- Test with ngrok: `ngrok http 5000`
- Check M-Pesa sandbox settings

### Can't connect to MikroTik
- Verify API is enabled: `/ip/service/enable api`
- Check firewall rule
- Verify credentials in .env

## Next Steps

1. Configure Frontend (captive portal HTML/CSS)
2. Setup Nginx reverse proxy
3. Enable SSL/TLS certificates
4. Configure database backups
5. Setup monitoring & alerting

See IMPLEMENTATION_GUIDE.md for production setup.
