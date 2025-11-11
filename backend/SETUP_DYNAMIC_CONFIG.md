# Dynamic Configuration Setup Guide

## What's New

The system now supports configuring MikroTik stations and payment methods through the database instead of hardcoded environment variables.

### Components Implemented

1. **Database Models**
   - MikroTikStation: Stores MikroTik connection details
   - PaymentMethodConfig: Stores M-Pesa payment configurations

2. **Admin API Routes** (/api/admin)
   - MikroTik Station management (CRUD)
   - Payment Method management (CRUD)
   - Connection testing
   - Public endpoints for retrieving active configurations

3. **Service Layer**
   - MikroTikService: Uses database station config with fallback
   - DarajaService: Uses database payment config with fallback
   - PaymentService: Automatically uses default payment method

## API Endpoints

### Authenticated Admin Endpoints

**MikroTik Stations:**
- GET /api/admin/stations - List all
- POST /api/admin/stations - Create
- GET /api/admin/stations/{id} - Get one
- PUT /api/admin/stations/{id} - Update
- DELETE /api/admin/stations/{id} - Delete
- POST /api/admin/stations/{id}/test - Test connection

**Payment Methods:**
- GET /api/admin/payment-methods - List all
- POST /api/admin/payment-methods - Create
- GET /api/admin/payment-methods/{id} - Get one
- PUT /api/admin/payment-methods/{id} - Update
- DELETE /api/admin/payment-methods/{id} - Delete

### Public Endpoints (No Auth)

- GET /api/admin/stations/public/active - Active stations
- GET /api/admin/stations/public/default - Default station
- GET /api/admin/payment-methods/public/active - Active methods
- GET /api/admin/payment-methods/public/default - Default method
- GET /api/admin/payment-methods/public/by-type/{type} - By type (paybill/till)

## First-Time Setup

### Step 1: Database Migration
Ensure database tables are created:
```sql
CREATE TABLE mikrotik_stations (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  ip_address VARCHAR(45) NOT NULL,
  username VARCHAR(120) NOT NULL,
  password VARCHAR(255) NOT NULL,
  port INTEGER DEFAULT 8728,
  use_ssl BOOLEAN DEFAULT FALSE,
  profile_name VARCHAR(120) DEFAULT 'default',
  identity VARCHAR(255),
  is_active BOOLEAN DEFAULT TRUE,
  is_default BOOLEAN DEFAULT FALSE,
  connection_status VARCHAR(50),
  last_connection_test DATETIME,
  created_at DATETIME,
  updated_at DATETIME
);

CREATE TABLE payment_method_configs (
  id VARCHAR(36) PRIMARY KEY,
  method_type VARCHAR(20) NOT NULL,
  name VARCHAR(120) NOT NULL,
  paybill_number VARCHAR(10),
  account_reference VARCHAR(50),
  till_number VARCHAR(10),
  description TEXT,
  is_active BOOLEAN DEFAULT TRUE,
  is_default BOOLEAN DEFAULT FALSE,
  created_at DATETIME,
  updated_at DATETIME
);
```

### Step 2: Add Initial Configuration

**Create MikroTik Station:**
```bash
curl -X POST http://localhost:5000/api/admin/stations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "name": "Main Branch",
    "ip_address": "192.168.1.1",
    "username": "admin",
    "password": "mikrotik_password",
    "port": 8728,
    "is_default": true
  }'
```

**Create Payment Method:**
```bash
curl -X POST http://localhost:5000/api/admin/payment-methods \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "method_type": "paybill",
    "name": "Main Paybill",
    "paybill_number": "600123",
    "account_reference": "WifiService",
    "is_default": true
  }'
```

### Step 3: Verify Configuration

**Check if configurations are set:**
```bash
# Get default station
curl http://localhost:5000/api/admin/stations/public/default

# Get default payment method
curl http://localhost:5000/api/admin/payment-methods/public/default
```

## How Services Use Configuration

### Before (Hardcoded)
```python
service = MikroTikService()
# Looked for env vars: MIKROTIK_HOST, MIKROTIK_USERNAME, etc.
```

### Now (Database-Driven)
```python
# Automatically uses default from database
service = MikroTikService()

# Or use specific configuration
service = MikroTikService(station=specific_station)
```

Same pattern for DarajaService and PaymentService.

## Error Handling

If no default configuration exists:
- MikroTikService raises: "No default MikroTik station configured"
- DarajaService raises: "No default payment method configured"
- Admin must add configuration through API first

## Migration Path

1. **Existing users:** Services continue working with defaults
2. **New users:** Must add configurations through admin API first
3. **No hardcoded changes:** Old env vars still work as fallback if needed

## Troubleshooting

Q: "No default station configured" error
A: Use POST /api/admin/stations with is_default: true

Q: Can I have multiple stations?
A: Yes! Add multiple and mark one as default. Others can be used by specific routes.

Q: What about payment method validation?
A: System ensures paybill operations use paybill config and till operations use till config

Q: How do I test the connection?
A: POST /api/admin/stations/{id}/test to verify connection

## Environment Variables

Environment variables are now OPTIONAL:
- If database has configurations, they take precedence
- If not, falls back to env vars for backward compatibility
- Recommended: Remove from .env once database configured
