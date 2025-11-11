# Deployment & Verification Checklist

Complete this checklist before going live with dynamic MikroTik & Payment configuration.

## 📦 Pre-Deployment

### Code Updates
- [ ] All backend service files updated (MikroTikService, DarajaService, PaymentService)
- [ ] Admin routes file includes all CRUD endpoints
- [ ] Database models properly defined
- [ ] Frontend dashboard files updated
- [ ] JavaScript files created (stations.js, payment-methods.js, dashboard.js updated)

### Database
- [ ] Migration file created: `001_create_dynamic_config_tables.sql`
- [ ] Database schema reviewed for correctness
- [ ] Indexes created on frequently queried columns
- [ ] Migration tested in development environment

### Dependencies
- [ ] No new Python packages required (using existing Flask-SQLAlchemy)
- [ ] No new NPM packages required (using Bootstrap/vanilla JS)
- [ ] All imports working correctly in backend

## 🔧 Deployment Steps

### Step 1: Database Migration
```bash
# Option A: Flask-SQLAlchemy (auto-create)
python -c "from app import db; db.create_all()"

# Option B: Manual SQL execution
mysql -u user -p database < backend/migrations/001_create_dynamic_config_tables.sql

# Option C: Using application migration tool (if available)
flask db upgrade
```
- [ ] Tables created successfully
- [ ] Indexes created
- [ ] No migration errors in logs

### Step 2: Backend Deployment
- [ ] Backend code deployed to production
- [ ] All Python files updated
- [ ] Services restarted
- [ ] No import errors in logs

### Step 3: Frontend Deployment
- [ ] Frontend files deployed
- [ ] Dashboard HTML updated
- [ ] JavaScript files in place
- [ ] CSS files accessible
- [ ] No 404 errors for static files

### Step 4: Verify Connectivity
```bash
# Test API endpoint availability
curl http://your-domain/api/admin/stations/public/default
curl http://your-domain/api/admin/payment-methods/public/default
```
- [ ] Public endpoints responding
- [ ] No 500 errors
- [ ] Proper JSON responses

## ✅ Post-Deployment Verification

### API Testing

#### MikroTik Stations
```bash
# List stations (authenticated)
curl -H "Authorization: Bearer YOUR_TOKEN" http://your-domain/api/admin/stations
```
- [ ] Returns 200
- [ ] Responds with empty array (or existing stations)
- [ ] No error messages

#### Payment Methods
```bash
# List payment methods (authenticated)
curl -H "Authorization: Bearer YOUR_TOKEN" http://your-domain/api/admin/payment-methods
```
- [ ] Returns 200
- [ ] Responds with empty array
- [ ] No error messages

### Dashboard Testing

#### Login
- [ ] Navigate to dashboard
- [ ] Login with admin credentials
- [ ] Redirects to dashboard
- [ ] Sidebar loads properly

#### Navigation
- [ ] Click "🌐 MikroTik Stations" - page displays
- [ ] Click "📱 Payment Methods" - page displays
- [ ] Click "Dashboard" - returns to main view
- [ ] All navigation links work

#### Add Station
```bash
Test adding a station with real MikroTik credentials:
```
- [ ] Form displays all fields
- [ ] Form validation works
- [ ] Submit creates station in database
- [ ] Success message appears
- [ ] Station appears in table
- [ ] Can edit station
- [ ] Can test connection
- [ ] Connection test works (✓ or appropriate error)

#### Add Payment Method
```bash
Test adding both Paybill and Till:
```
- [ ] Form displays correctly
- [ ] Method type selector works
- [ ] Form fields change based on type
- [ ] Paybill requires: number, account reference
- [ ] Till requires: till number
- [ ] Submit creates method in database
- [ ] Success message appears
- [ ] Method appears in table
- [ ] Can edit method
- [ ] Can delete method

### Database Verification

#### Check Tables Exist
```bash
# Connect to database
mysql -u user -p database

# Check tables
SHOW TABLES LIKE 'mikrotik%';
SHOW TABLES LIKE 'payment%';

# Check structure
DESCRIBE mikrotik_stations;
DESCRIBE payment_method_configs;
```
- [ ] Both tables exist
- [ ] All columns present
- [ ] Correct data types
- [ ] Indexes created

#### Check Data
```bash
# After adding via UI
SELECT * FROM mikrotik_stations;
SELECT * FROM payment_method_configs;
```
- [ ] Data inserted correctly
- [ ] Default station is marked
- [ ] Default method is marked
- [ ] Timestamps working

### Service Integration Testing

#### MikroTik Service
```python
# Test that service uses database config
from app.services.mikrotik_service import MikroTikService
from app.models import MikroTikStation

service = MikroTikService()  # Should use default from DB
# Should not raise error if default station exists
```
- [ ] Service initializes without error
- [ ] Service uses database default
- [ ] Connection attempts work
- [ ] Error handling appropriate

#### Daraja Service
```python
# Test that service uses payment method from DB
from app.services.daraja_service import DarajaService
from app.models import PaymentMethodConfig

service = DarajaService()  # Should use default from DB
# Should not raise error if default method exists
```
- [ ] Service initializes without error
- [ ] Service uses database default
- [ ] Payment method validation works
- [ ] Error handling appropriate

#### Payment Service
```python
# Test that payment initiation uses DB config
from app.services.payment_service import PaymentService

service = PaymentService()
# Should retrieve and use payment method from DB
```
- [ ] Service initializes without error
- [ ] Retrieves payment method from DB
- [ ] Passes to Daraja service correctly
- [ ] Error handling appropriate

### Backward Compatibility

#### Environment Variables (Optional)
- [ ] System works with DB config (primary)
- [ ] System falls back to env vars if no DB (secondary)
- [ ] Old code patterns still work
- [ ] No breaking changes to existing APIs

### Error Handling

#### Validation
```bash
# Test validation errors
curl -X POST http://your-domain/api/admin/stations \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test"}'  # Missing required fields
```
- [ ] Returns 400 error
- [ ] Error message describes issue
- [ ] No data created in DB
- [ ] Proper error format

#### Authorization
```bash
# Test auth requirement
curl -X GET http://your-domain/api/admin/stations
# No authorization header
```
- [ ] Returns 403 or 401
- [ ] Redirects to login if needed
- [ ] Public endpoints work without auth

#### Not Found
```bash
# Test 404 handling
curl http://your-domain/api/admin/stations/invalid-id \
  -H "Authorization: Bearer TOKEN"
```
- [ ] Returns 404
- [ ] Error message indicates not found
- [ ] No exception in logs

### Edge Cases

#### Delete Protection
- [ ] Cannot delete last station - returns error
- [ ] Cannot delete last payment method of type - returns error
- [ ] Can delete if multiple exist - works
- [ ] Default reassignment works when deleting

#### Default Reassignment
- [ ] Deleting default station assigns new default
- [ ] Deleting default method assigns new default
- [ ] First added becomes default if none set
- [ ] Can manually set default

#### Duplicate Names
- [ ] Cannot create station with duplicate name
- [ ] Error message clear
- [ ] Edit allows same name on same record

#### Data Types
- [ ] Port number stored as integer
- [ ] Booleans stored correctly
- [ ] Timestamps created automatically
- [ ] UUIDs generated properly

## 🔒 Security Checks

- [ ] Admin authentication required for all write operations
- [ ] Passwords not exposed in list responses
- [ ] Passwords only shown when admin requests with flag
- [ ] SQL injection prevention (parameterized queries)
- [ ] CSRF protection enabled (if applicable)
- [ ] Rate limiting on API endpoints (recommended)
- [ ] Input validation on all fields
- [ ] No sensitive data in logs

## 📊 Performance Testing

### Load Testing
```bash
# Test with multiple concurrent requests
ab -n 100 -c 10 http://your-domain/api/admin/stations/public/default
```
- [ ] Responds under 200ms
- [ ] No connection timeouts
- [ ] Proper error handling under load
- [ ] Database connections not exhausted

### Query Performance
- [ ] Default station query uses index
- [ ] Default method query uses index
- [ ] List
