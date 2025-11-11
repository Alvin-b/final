# WiFi Management System - API Documentation

## Base URL
```
http://localhost:5000/api
```

## Authentication
All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

---

## Authentication Endpoints

### Admin Registration
**POST** `/auth/admin/register`

Request:
```json
{
    "email": "admin@example.com",
    "password": "secure_password"
}
```

Response:
```json
{
    "message": "Admin registered successfully",
    "admin_id": 1
}
```

### Admin Login
**POST** `/auth/admin/login`

Request:
```json
{
    "email": "admin@example.com",
    "password": "secure_password"
}
```

Response:
```json
{
    "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "expires_in": 3600
}
```

---

## WiFi Plans

### List All Plans
**GET** `/plans`

Response:
```json
[
    {
        "id": 1,
        "name": "Basic Plan",
        "price": 100,
        "duration_days": 7,
        "bandwidth_limit_gb": 5,
        "description": "Basic internet access"
    }
]
```

### Create Plan (Admin Only)
**POST** `/plans`

Request:
```json
{
    "name": "Premium Plan",
    "price": 500,
    "duration_days": 30,
    "bandwidth_limit_gb": 50,
    "description": "Premium internet access with higher bandwidth"
}
```

### Update Plan (Admin Only)
**PUT** `/plans/{plan_id}`

Request: Same as Create

### Delete Plan (Admin Only)
**DELETE** `/plans/{plan_id}`

---

## WiFi Users

### List Users (Admin Only)
**GET** `/users?page=1&limit=10`

Response:
```json
{
    "users": [
        {
            "id": 1,
            "username": "john_doe",
            "phone_number": "+254712345678",
            "plan_name": "Basic Plan",
            "expiry_date": "2024-12-31T23:59:59",
            "is_active": true,
            "data_used_mb": 450,
            "created_at": "2024-01-01T00:00:00"
        }
    ],
    "total": 50,
    "page": 1
}
```

### User Statistics (Admin Only)
**GET** `/users/stats`

Response:
```json
{
    "total_users": 150,
    "active_users": 120,
    "expired_users": 30,
    "total_data_consumed_gb": 2500
}
```

### Get User Traffic (Admin Only)
**GET** `/users/{user_id}/traffic`

Response:
```json
{
    "user_id": 1,
    "download_mb": 1200,
    "upload_mb": 450,
    "total_mb": 1650,
    "plan_limit_gb": 5,
    "percentage_used": 33
}
```

### Disable User (Admin Only)
**POST** `/users/{user_id}/disable`

### Enable User (Admin Only)
**POST** `/users/{user_id}/enable`

---

## Payments

### List Payments (Admin Only)
**GET** `/payments?page=1&limit=10`

Response:
```json
{
    "payments": [
        {
            "id": 1,
            "phone_number": "+254712345678",
            "amount": 100,
            "status": "completed",
            "reference": "MPN123456789",
            "created_at": "2024-01-01T12:00:00",
            "completed_at": "2024-01-01T12:05:00"
        }
    ],
    "total": 500,
    "page": 1
}
```

### Initiate Payment
**POST** `/payments/initiate`

Request:
```json
{
    "phone_number": "+254712345678",
    "amount": 100,
    "plan_id": 1
}
```

Response:
```json
{
    "request_id": "REQUEST123",
    "status": "initiated",
    "message": "STK Push sent to phone"
}
```

### Payment Callback (Webhook)
**POST** `/payments/callback`

Request (from Daraja):
```json
{
    "Body": {
        "stkCallback": {
            "MerchantRequestID": "REQUEST123",
            "CheckoutRequestID": "ws_CO_311222000200000A",
            "ResultCode": 0,
            "ResultDesc": "The service request has been processed successfully.",
            "CallbackMetadata": {
                "Item": [
                    {
                        "Name": "Amount",
                        "Value": 100
                    },
                    {
                        "Name": "MpesaReceiptNumber",
                        "Value": "MPN123456789"
                    },
                    {
                        "Name": "PhoneNumber",
                        "Value": "254712345678"
                    }
                ]
            }
        }
    }
}
```

---

## Dashboard

### Dashboard Statistics (Admin Only)
**GET** `/dashboard/stats`

Response:
```json
{
    "total_users": 150,
    "active_users": 120,
    "total_plans": 5,
    "total_revenue": 25000
}
```

### Revenue Data (Admin Only)
**GET** `/dashboard/revenue`

Response:
```json
{
    "labels": ["2024-01-01", "2024-01-02", "2024-01-03"],
    "amounts": [5000, 3500, 2800]
}
```

---

## Captive Portal (Public)

### Public Plans
**GET** `/captive/plans`

Response: Same as `/plans`

### User Registration
**POST** `/captive/register`

Request:
```json
{
    "username": "john_doe",
    "password": "password123",
    "phone_number": "+254712345678",
    "plan_id": 1
}
```

Response:
```json
{
    "user_id": 1,
    "message": "Registration successful. Please initiate payment.",
    "amount": 100,
    "payment_request_id": "REQUEST123"
}
```

### User Login
**POST** `/captive/login`

Request:
```json
{
    "username": "john_doe",
    "password": "password123"
}
```

Response:
```json
{
    "token": "user_token_xyz",
    "user_id": 1,
    "plan_name": "Basic Plan",
    "data_remaining_gb": 4.5
}
```

---

## Error Responses

### 400 Bad Request
```json
{
    "error": "Invalid input",
    "message": "Phone number is required"
}
```

### 401 Unauthorized
```json
{
    "error": "Unauthorized",
    "message": "Invalid or missing token"
}
```

### 404 Not Found
```json
{
    "error": "Not found",
    "message": "Plan not found"
}
```

### 500 Internal Server Error
```json
{
    "error": "Internal server error",
    "message": "An unexpected error occurred"
}
```

---

## Rate Limiting

API endpoints are rate-limited to prevent abuse:
- Authentication endpoints: 5 requests per minute
- Regular endpoints: 60 requests per minute
- Payment endpoints: 10 requests per minute

---

## RADIUS Server

### Configuration
- Host: 0.0.0.0
- Port: 1812 (UDP)
- Secret: testing123 (configurable)

### Usage
RADIUS server authenticates WiFi users against the database. Configure your WiFi hotspot to use this RADIUS server:

1. MikroTik Hotspot → Authentication → Radius Server: `<your_server_ip>:1812`
2. Secret: `testing123`

Users connecting to WiFi will be authenticated using their username/password stored in the system.
