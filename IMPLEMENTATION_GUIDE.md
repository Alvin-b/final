# WiFi Management System - Implementation Guide

## Overview
Complete WiFi management system with MikroTik integration, M-Pesa payment processing, and RADIUS authentication.

## Architecture

### Components
1. **Backend API** (Flask + SQLAlchemy)
   - User management
   - Plan management
   - Payment processing
   - RADIUS integration
   - Dashboard & analytics

2. **RADIUS Server** (UDP/1812 & 1813)
   - User authentication
   - Session accounting
   - Real-time usage tracking

3. **MikroTik Integration**
   - Hotspot user management
   - Bandwidth management
   - Session monitoring

4. **Frontend** (Captive Portal)
   - Plan selection
   - Payment initiation
   - Login interface

## Deployment Setup

### Prerequisites
- Python 3.8+
- PostgreSQL or SQLite
- MikroTik RouterOS with API enabled
- M-Pesa Daraja API credentials

### Step 1: Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Configure Environment

Edit `.env`:
```
FLASK_ENV=production
DATABASE_URL=postgresql://user:password@localhost/wifidb
MIKROTIK_HOST=192.168.1.1
DARAJA_CONSUMER_KEY=your_key
DARAJA_CONSUMER_SECRET=your_secret
```

### Step 3: Initialize Database

```bash
flask db init
flask db migrate
flask db upgrade
```

### Step 4: Create Admin User

```bash
python -c "
from app import create_app, db
from app.models import Admin
app = create_app()
with app.app_context():
    admin = Admin(email='admin@example.com', full_name='Admin')
    admin.set_password('password123')
    db.session.add(admin)
    db.session.commit()
"
```

### Step 5: Start Services

```bash
# Terminal 1: Backend API
python run.py

# Terminal 2: RADIUS Server
python ../radius/radius_server.py
```

## API Endpoints

### Authentication
- `POST /api/auth/login` - Admin login
- `POST /api/auth/verify` - WiFi user verification
- `GET /api/auth/profile` - Get admin profile

### Users
- `GET /api/users` - List users
- `GET /api/users/<user_id>` - User details
- `POST /api/users/<user_id>/disable` - Disable user
- `POST /api/users/<user_id>/enable` - Enable user

### Plans
- `GET /api/plans` - List plans
- `POST /api/plans` - Create plan
- `PUT /api/plans/<plan_id>` - Update plan
- `DELETE /api/plans/<plan_id>` - Delete plan

### Payments
- `POST /api/payments/initiate` - Start payment
- `POST /api/payments/callback` - Daraja webhook
- `GET /api/payments` - Payment history

### Hotspot
- `GET /api/hotspot/sessions` - Active sessions
- `POST /api/hotspot/user/<username>/provision` - Add user
- `POST /api/hotspot/user/<username>/disconnect` - Disconnect user

### Accounting
- `GET /api/accounting` - Usage records
- `GET /api/accounting/summary` - Usage summary
- `GET /api/accounting/user/<username>` - User usage

### Health
- `GET /api/health` - Liveness probe
- `GET /api/readiness` - Readiness probe

## MikroTik Configuration

### 1. Enable RADIUS on MikroTik

```
/radius
add service=hotspot address=<backend-ip> secret=radiussecret
```

### 2. Configure Hotspot with RADIUS

```
/ip/hotspot/profile/set hotspot authentication=radius
```

### 3. Test RADIUS Connection

```bash
radtest testuser testpass <radius-server-ip> 1812 radiussecret
```

## M-Pesa Integration

### 1. Daraja API Setup

Register at https://developer.safaricom.co.ke

### 2. Configure Credentials

Add to `.env`:
```
DARAJA_CONSUMER_KEY=your_consumer_key
DARAJA_CONSUMER_SECRET=your_consumer_secret
DARAJA_BUSINESS_SHORT_CODE=123456
DARAJA_PASSKEY=your_passkey
```

### 3. Testing

```bash
curl -X POST http://localhost:5000/api/payments/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "254712345678",
    "plan_id": "plan-id"
  }'
```

## Docker Deployment

### Using Docker Compose

```bash
docker-compose up -d
```

Services:
- Backend: http://localhost:5000
- RADIUS: 0.0.0.0:1812 (auth), 0.0.0.0:1813 (accounting)

### Manual Docker Build

```bash
# Backend
docker build -t wifi-backend backend/
docker run -e DATABASE_URL=... -p 5000:5000 wifi-backend

# RADIUS
docker build -t wifi-radius radius/
docker run -p 1812:1812/udp -p 1813:1813/udp wifi-radius
```

## Testing

### 1. Test Authentication

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "password123"
  }'
```

### 2. Test RADIUS

```bash
radtest username password <server-ip> 1812 radiussecret
```

### 3. Create Test Plan

```bash
curl -X POST http://localhost:5000/api/plans \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "name": "Basic Plan",
    "price": 100,
    "duration_days": 30
  }'
```

## Troubleshooting

### RADIUS Connection Failed
- Check MikroTik firewall allows 1812/1813
- Verify RADIUS_SECRET matches MikroTik config
- Check backend server logs

### M-Pesa Callback Not Received
- Verify callback URL is publicly accessible
- Check firewall allows incoming requests
- Verify Daraja credentials are correct

### Users Can't Connect
- Verify user is active and not expired
- Check RADIUS server is running
- Test with radtest utility

## Monitoring

### Health Checks
```bash
curl http://localhost:5000/api/health
curl http://localhost:5000/api/readiness
```

### View RADIUS Accounting
```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:5000/api/accounting
```

### Usage Statistics
```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:5000/api/accounting/summary?days=30
```

## Security Considerations

1. **Change default secrets**:
   - JWT_SECRET_KEY
   - RADIUS_SECRET
   - Database password

2. **Use HTTPS** in production
   - Generate SSL certificates
   - Configure reverse proxy (Nginx/Apache)

3. **Firewall Rules**:
   - Restrict RADIUS to trusted IPs
   - Protect API with rate limiting
   - Use JWT token expiration

4. **Database**:
   - Use PostgreSQL for production
   - Enable connection pooling
   - Regular backups

## Performance Optimization

1. **Database**:
   - Index frequently queried fields
   - Use connection pooling
   - Archive old accounting records

2. **Caching**:
   - Cache plan data in Redis
   - Cache user status checks
   - Short-lived payment status cache

3. **Load Balancing**:
   - Deploy multiple API instances
   - Use load balancer for failover
   - Separate RADIUS servers if needed

## Support & Debugging

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

View system logs:
```bash
tail -f /var/log/wifi-management/backend.log
tail -f /var/log/wifi-management/radius.log
```

## Version History

- v1.0 - Initial release
  - MikroTik integration
  - M-Pesa payments
  - RADIUS authentication
  - User management
  - Analytics dashboard
