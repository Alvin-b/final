-- Migration: Create MikroTik Stations and Payment Methods Tables

-- Create MikroTik Stations Table
CREATE TABLE IF NOT EXISTS mikrotik_stations (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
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
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY idx_is_default (is_default),
    KEY idx_is_active (is_active)
);

-- Create Payment Method Configs Table
CREATE TABLE IF NOT EXISTS payment_method_configs (
    id VARCHAR(36) PRIMARY KEY,
    method_type VARCHAR(20) NOT NULL,
    name VARCHAR(120) NOT NULL,
    paybill_number VARCHAR(10),
    account_reference VARCHAR(50),
    till_number VARCHAR(10),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    is_default BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY idx_method_type (method_type),
    KEY idx_is_default (is_default),
    KEY idx_is_active (is_active)
);
