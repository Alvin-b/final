from app import db
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
import uuid

class Admin(db.Model):
    __tablename__ = 'admins'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class WifiPlan(db.Model):
    __tablename__ = 'wifi_plans'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    bandwidth_limit = db.Column(db.Integer)
    duration_days = db.Column(db.Integer, nullable=False)
    daily_limit = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    users = db.relationship('WifiUser', backref='plan', lazy=True, cascade='all, delete-orphan')

class WifiUser(db.Model):
    __tablename__ = 'wifi_users'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    plan_id = db.Column(db.String(36), db.ForeignKey('wifi_plans.id'), nullable=False)

    is_active = db.Column(db.Boolean, default=True)
    activation_date = db.Column(db.DateTime)
    expiry_date = db.Column(db.DateTime)

    data_used = db.Column(db.Float, default=0)
    last_activity = db.Column(db.DateTime)

    mac_address = db.Column(db.String(17))
    ip_address = db.Column(db.String(15))
    mikrotik_user_id = db.Column(db.String(120))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    payments = db.relationship('Payment', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_expired(self):
        if not self.expiry_date:
            return False
        return datetime.utcnow() > self.expiry_date

class Payment(db.Model):
    __tablename__ = 'payments'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('wifi_users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)

    status = db.Column(db.String(20), default='pending')
    checkout_request_id = db.Column(db.String(255), unique=True)
    merchant_request_id = db.Column(db.String(255))

    mpesa_response = db.Column(db.JSON)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

class RadiusAccounting(db.Model):
    __tablename__ = 'radius_accounting'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(120), nullable=False)
    session_id = db.Column(db.String(255), unique=True)
    acct_status_type = db.Column(db.String(50))

    input_octets = db.Column(db.BigInteger, default=0)
    output_octets = db.Column(db.BigInteger, default=0)
    input_packets = db.Column(db.BigInteger, default=0)
    output_packets = db.Column(db.BigInteger, default=0)
    session_time = db.Column(db.Integer, default=0)

    nas_ip_address = db.Column(db.String(15))
    user_ip_address = db.Column(db.String(15))
    mac_address = db.Column(db.String(17))

    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def bytes_sent(self):
        return self.output_octets or 0

    @property
    def bytes_received(self):
        return self.input_octets or 0

    @property
    def session_duration(self):
        return self.session_time or 0


class MikroTikStation(db.Model):
    """MikroTik RouterOS connection details"""
    __tablename__ = 'mikrotik_stations'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(120), nullable=False, unique=True)
    ip_address = db.Column(db.String(15), nullable=False)
    username = db.Column(db.String(120), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    port = db.Column(db.Integer, default=8728)
    use_ssl = db.Column(db.Boolean, default=False)
    
    profile_name = db.Column(db.String(120), default='default')
    identity = db.Column(db.String(120))
    mikrotik_version = db.Column(db.String(50))
    
    is_active = db.Column(db.Boolean, default=True)
    last_connection_test = db.Column(db.DateTime)
    connection_status = db.Column(db.String(20), default='untested')
    
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_password=False):
        data = {
            'id': self.id,
            'name': self.name,
            'ip_address': self.ip_address,
            'username': self.username,
            'port': self.port,
            'use_ssl': self.use_ssl,
            'profile_name': self.profile_name,
            'identity': self.identity,
            'mikrotik_version': self.mikrotik_version,
            'is_active': self.is_active,
            'is_default': self.is_default,
            'connection_status': self.connection_status,
            'last_connection_test': self.last_connection_test.isoformat() if self.last_connection_test else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        if include_password:
            data['password'] = self.password
        return data


class PaymentMethodConfig(db.Model):
    """Payment method configuration (M-Pesa Paybill or Till)"""
    __tablename__ = 'payment_method_configs'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    method_type = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    
    paybill_number = db.Column(db.String(10))
    account_reference = db.Column(db.String(50))
    
    till_number = db.Column(db.String(10))
    
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    is_default = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        data = {
            'id': self.id,
            'method_type': self.method_type,
            'name': self.name,
            'description': self.description,
            'is_active': self.is_active,
            'is_default': self.is_default,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        
        if self.method_type == 'paybill':
            data['paybill_number'] = self.paybill_number
            data['account_reference'] = self.account_reference
        elif self.method_type == 'till':
            data['till_number'] = self.till_number
            
        return data
