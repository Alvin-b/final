# API Testing Guide - MikroTik & Payment Configuration

This guide provides curl examples to test all new API endpoints.

## 📌 Prerequisites

```bash
# Set your values
export BASE_URL="http://localhost:5000"
export ADMIN_TOKEN="your_admin_jwt_token"
export STATION_ID="station_uuid_here"
export METHOD_ID="method_uuid_here"
```

## 🌐 MikroTik Stations Endpoints

### 1. List All Stations (Authenticated)

```bash
curl -X GET "$BASE_URL/api/admin/stations" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Response**:
```json
{
  "success": true,
  "stations": [
    {
      "id": "uuid",
      "name": "Main Branch",
      "ip_address": "192.168.1.1",
      "port": 8728,
      "is_default": true,
      "is_active": true,
      "connection_status": "active"
    }
  ]
}
```

### 2. Create New Station

```bash
curl -X POST "$BASE_URL/api/admin/stations" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Main Branch",
    "ip_address": "192.168.1.1",
    "username": "admin",
    "password": "password123",
    "port": 8728,
    "use_ssl": false,
    "profile_name": "default",
    "identity": "main-mikrotik",
    "is_active": true,
    "is_default": true
  }'
```

**Response**:
```json
{
  "success": true,
  "message": "Station created successfully",
  "station": {
    "id": "uuid",
    "name": "Main Branch",
    ...
  }
}
```

### 3. Get Specific Station

```bash
curl -X GET "$BASE_URL/api/admin/stations/$STATION_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

### 4. Update Station

```bash
curl -X PUT "$BASE_URL/api/admin/stations/$STATION_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Name",
    "ip_address": "192.168.1.100",
    "port": 8728,
    "is_active": true,
    "is_default": true
  }'
```

⚠️ **Note**: Password is optional when updating. If not provided, old password is kept.

### 5. Delete Station

```bash
curl -X DELETE "$BASE_URL/api/admin/stations/$STATION_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Error Response** (if last station):
```json
{
  "success": false,
  "message": "Cannot delete the last station"
}
```

### 6. Test Station Connection

```bash
curl -X POST "$BASE_URL/api/admin/stations/$STATION_ID/test" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Response**:
```json
{
  "success": true,
  "connection_status": "active",
  "version": "6.48.2"
}
```

### 7. Get Active Stations (Public - No Auth)

```bash
curl -X GET "$BASE_URL/api/admin/stations/public/active"
```

**Response**:
```json
{
  "success": true,
  "stations": [
    {
      "id": "uuid",
      "name": "Main Branch",
      "ip_address": "192.168.1.1",
      "is_active": true
    }
  ]
}
```

### 8. Get Default Station (Public)

```bash
curl -X GET "$BASE_URL/api/admin/stations/public/default"
```

**Response**:
```json
{
  "success": true,
  "station": {
    "id": "uuid",
    "name": "Main Branch",
    "ip_address": "192.168.1.1"
  }
}
```

## 📱 Payment Methods Endpoints

### 1. List All Payment Methods (Authenticated)

```bash
curl -X GET "$BASE_URL/api/admin/payment-methods" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Response**:
```json
{
  "success": true,
  "payment_methods": [
    {
      "id": "uuid",
      "method_type": "paybill",
      "name": "Main Paybill",
      "paybill_number": "600123",
      "account_reference": "WifiService",
      "is_default": true,
      "is_active": true
    }
  ]
}
```

### 2. Create Paybill Payment Method

```bash
curl -X POST "$BASE_URL/api/admin/payment-methods" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "method_type": "paybill",
    "name": "Main Paybill",
    "paybill_number": "600123",
    "account_reference": "WifiService",
    "description": "Primary M-Pesa payment",
    "is_active": true,
    "is_default": true
  }'
```

### 3. Create Till Payment Method

```bash
curl -X POST "$BASE_URL/api/admin/payment-methods" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "method_type": "till",
    "name": "Shop Till",
    "till_number": "547858",
    "description": "Walk-in customer payments",
    "is_active": true,
    "is_default": false
  }'
```

### 4. Get Specific Payment Method

```bash
curl -X GET "$BASE_URL/api/admin/payment-methods/$METHOD_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

### 5. Update Payment Method

```bash
curl -X PUT "$BASE_URL/api/admin/payment-methods/$METHOD_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Name",
    "paybill_number": "600456",
    "account_reference": "WiFiNew",
    "is_active": true,
    "is_default": true
  }'
```

### 6. Delete Payment Method

```bash
curl -X DELETE "$BASE_URL/api/admin/payment-methods/$METHOD_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Error Response** (if last of type):
```json
{
  "success": false,
  "message": "Cannot delete the last paybill method"
}
```

### 7. Get Active Payment Methods (Public)

```bash
curl -X GET "$BASE_URL/api/admin/payment-methods/public/active"
```

### 8. Get Default Payment Method (Public)

```bash
curl -X GET "$BASE_URL/api/admin/payment-methods/public/default"
```

### 9. Get Methods by Type (Public)

```bash
# Get all Paybill methods
curl -X GET "$BASE_URL/api/admin/payment-methods/public/by-type/paybill"

# Get all Till methods
curl -X GET "$BASE_URL/api/admin/payment-methods/public/by-type/till"
```

**Response**:
```json
{
  "success": true,
  "payment_methods": [
    {
      "id": "uuid",
      "method_type": "paybill",
      "name": "Main Paybill",
      "paybill_number": "600123",
      "is_active": true
    }
  ]
}
```

## 🧪 Complete Test Workflow

### Step 1: Add Station

```bash
STATION_RESPONSE=$(curl -s -X POST "$BASE_URL/api/admin/stations" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Station",
    "ip_address": "192.168.1.1",
    "username": "admin",
    "password": "test123",
    "is_default": true
  }')

STATION_ID=$(echo $STATION_RESPONSE | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
echo "Created station: $STATION_ID"
```

### Step 2: Test Connection

```bash
curl -X POST "$BASE_URL/api/admin/stations/$STATION_ID/test" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

### Step 3: Add Payment Method

```bash
METHOD_RESPONSE=$(curl -s -X POST "$BASE_URL/api/admin/payment-methods" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "method_type": "paybill",
    "name": "Test Paybill",
    "paybill_number": "600123",
    "account_reference": "TestWifi",
    "is_default": true
  }')

METHOD_ID=$(echo $METHOD_RESPONSE | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
echo "Created payment method: $METHOD_ID"
```

### Step 4: Verify Public Access

```bash
# Get default station (no auth needed)
curl "$BASE_URL/api/admin/stations/public/default"

# Get default payment method (no auth needed)
curl "$BASE_URL/api/admin/payment-methods/public/default"
```

## 🔍 Error Scenarios

### Missing Required Field

```bash
curl -X POST "$BASE_URL/api/admin/stations" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test"
    # Missing ip_address
  }'
```

**Response**:
```json
{
  "success": false,
  "message": "Missing required fields"
}
```

### Duplicate Station Name

```bash
# Try to create station with existing name
curl -X POST "$BASE_URL/api/admin/stations" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Main Branch",  # Already exists
    "ip_address": "192.168.1.5",
    "username": "admin",
    "password": "test"
  }'
```

**Response**:
```json
{
  "success": false,
  "message": "Station name already exists"
}
```

### Invalid Payment Method Type

```bash
curl -X POST "$BASE_URL/api/admin/payment-methods" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  
