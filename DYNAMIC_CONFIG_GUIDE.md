# Dynamic MikroTik & Payment Configuration Guide

## Overview
The system now supports dynamic configuration of MikroTik stations and payment methods through the admin dashboard database. This eliminates hardcoded environment variables and allows runtime configuration.

## Architecture Changes

### 1. Database Models Added
- **MikroTikStation**: Stores MikroTik connection details
  - Fields: id, name, ip_address, username, password, port, use_ssl, profile_name, identity, is_active, is_default, connection_status, last_connection_test, created_at, updated_at
  
- **PaymentMethodConfig**: Stores M-Pesa payment configurations
  - Fields: id, method_type (paybill/till), name, paybill_number, account_reference, till_number, description, is_active, is_default, created_at, updated_at

### 2. Service Layer Updates

#### MikroTikService
- Old: Hardcoded env variables
- New: Database-driven with fallback
- Usage: service = MikroTikService() uses default from DB

#### DarajaService (M-Pesa)
- Old: Hardcoded paybill/till numbers
- New: Database-driven with fallback
- Usage: service = DarajaService() uses default from DB

#### PaymentService
- Automatically retrieves default payment method from database
- No code changes needed, works automatically

## Admin API Endpoints

### MikroTik Station Management
**Base URL**: /api/admin/stations

- GET /api/admin/stations - List all stations (Auth required)
- POST /api/admin/stations - Create new station (Auth required)
- GET /api/admin/stations/{id} - Get station details (Auth required)
- PUT /api/admin/stations/{id} - Update station (Auth required)
- DELETE /api/admin/stations/{id} - Delete station (Auth required)
- POST /api/admin/stations/{id}/test - Test connection (Auth required)

### Payment Method Management
**Base URL**: /api/admin/payment-methods

- GET /api/admin/payment-methods - List all methods (Auth required)
- POST /api/admin/payment-methods - Create new method (Auth required)
- GET /api/admin/payment-methods/{id} - Get method details (Auth required)
- PUT /api/admin/payment-methods/{id} - Update method (Auth required)
- DELETE /api/admin/payment-methods/{id} - Delete method (Auth required)

### Public Endpoints (No Authentication)

- GET /api/admin/stations/public/active - Get all active stations
- GET /api/admin/stations/public/default - Get default station
- GET /api/admin/payment-methods/public/active - Get all active payment methods
- GET /api/admin/payment-methods/public/default - Get default payment method
- GET /api/admin/payment-methods/public/by-type/{type} - Get methods by type

## Key Features

✅ Multi-Station Support - Add multiple MikroTik stations, set one as default
✅ Multiple Payment Methods - Support both Paybill and Till
✅ Backward Compatibility - Services use database defaults automatically
✅ Security - Admin authentication required for modifications
✅ Connection Testing - Test MikroTik connections directly from admin panel

## Configuration Flow

1. Admin adds first MikroTik station → Automatically set as default
2. Admin adds first payment method → Automatically set as default
3. System uses defaults for all connections automatically
4. Can add more stations/methods and switch defaults as needed

## Troubleshooting

- "No default MikroTik station": Add at least one station and mark as default
- "No default payment method": Add at least one payment method and mark as default
- "Cannot delete the last station/method": System enforces at least one of each
- Connection test fails: Verify IP, username, password, and firewall rules

## Next Steps

1. Database migration to create tables
2. Admin Dashboard UI for managing configurations
3. Captive portal update to display available payment methods
4. Integration testing
5. Documentation updates
