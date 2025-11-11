#!/usr/bin/env python3
import socket, hashlib, struct, sys, logging, os, select
from typing import Tuple
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from app import create_app
from app.models import WifiUser, RadiusAccounting
from app import db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RADIUS_ACCESS_REQUEST = 1
RADIUS_ACCESS_ACCEPT = 2
RADIUS_ACCESS_REJECT = 3
RADIUS_ACCOUNTING_REQUEST = 4
RADIUS_ACCOUNTING_RESPONSE = 5

ATTR_USER_NAME = 1
ATTR_USER_PASSWORD = 2
ATTR_SESSION_TIMEOUT = 27
ATTR_ACCT_SESSION_ID = 44
ATTR_ACCT_STATUS_TYPE = 40
ATTR_ACCT_INPUT_OCTETS = 42
ATTR_ACCT_OUTPUT_OCTETS = 43
ATTR_ACCT_SESSION_TIME = 46

class RADIUSServer:
    def __init__(self, host='0.0.0.0', auth_port=1812, acct_port=1813, secret='testing123'):
        self.host = host
        self.auth_port = auth_port
        self.acct_port = acct_port
        self.secret = secret.encode()
        self.auth_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.acct_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.app = create_app()

    def start(self):
        self.auth_sock.bind((self.host, self.auth_port))
        self.acct_sock.bind((self.host, self.acct_port))
        logger.info(f'RADIUS Auth on {self.host}:{self.auth_port}')
        logger.info(f'RADIUS Acct on {self.host}:{self.acct_port}')
        
        try:
            while True:
                readable, _, _ = select.select([self.auth_sock, self.acct_sock], [], [])
                for sock in readable:
                    data, addr = sock.recvfrom(4096)
                    if sock == self.auth_sock:
                        self.handle_auth_request(data, addr)
                    else:
                        self.handle_acct_request(data, addr)
        except KeyboardInterrupt:
            logger.info('RADIUS stopped')
            self.auth_sock.close()
            self.acct_sock.close()

    def handle_auth_request(self, data: bytes, addr):
        try:
            code, packet_id, length, authenticator, attributes = self.parse_packet(data)
            if code == RADIUS_ACCESS_REQUEST:
                self.handle_access_request(attributes, packet_id, authenticator, addr)
        except Exception as e:
            logger.error(f'Auth error from {addr}: {e}')

    def handle_acct_request(self, data: bytes, addr):
        try:
            code, packet_id, length, authenticator, attributes = self.parse_packet(data)
            if code == RADIUS_ACCOUNTING_REQUEST:
                self.handle_accounting_request(attributes, packet_id, authenticator, addr)
        except Exception as e:
            logger.error(f'Acct error from {addr}: {e}')

    def parse_packet(self, data: bytes) -> Tuple:
        code = data[0]
        packet_id = data[1]
        length = struct.unpack('!H', data[2:4])[0]
        authenticator = data[4:20]
        attributes = {}
        pos = 20
        
        while pos < min(len(data), length):
            attr_type = data[pos]
            attr_length = data[pos + 1]
            attr_value = data[pos + 2:pos + attr_length]
            
            if attr_type == ATTR_USER_NAME:
                attributes['username'] = attr_value.decode()
            elif attr_type == ATTR_USER_PASSWORD:
                attributes['password'] = attr_value
            elif attr_type == ATTR_ACCT_SESSION_ID:
                attributes['session_id'] = attr_value.decode()
            elif attr_type == ATTR_ACCT_STATUS_TYPE:
                attributes['acct_status_type'] = attr_value.decode()
            elif attr_type == ATTR_ACCT_INPUT_OCTETS:
                attributes['input_octets'] = struct.unpack('!I', attr_value)[0]
            elif attr_type == ATTR_ACCT_OUTPUT_OCTETS:
                attributes['output_octets'] = struct.unpack('!I', attr_value)[0]
            elif attr_type == ATTR_ACCT_SESSION_TIME:
                attributes['session_time'] = struct.unpack('!I', attr_value)[0]
            
            pos += attr_length
        
        return code, packet_id, length, authenticator, attributes

    def handle_access_request(self, attributes: dict, packet_id: int, authenticator: bytes, addr):
        username = attributes.get('username')
        password = attributes.get('password')
        
        if not username or not password:
            logger.warning(f'Missing credentials from {addr}')
            self.send_reject(packet_id, authenticator, addr)
            return
        
        with self.app.app_context():
            user = WifiUser.query.filter_by(username=username).first()
            if not user:
                logger.warning(f'User {username} not found')
                self.send_reject(packet_id, authenticator, addr)
                return
            
            if not user.check_password(password.decode() if isinstance(password, bytes) else password):
                logger.warning(f'Invalid password for {username}')
                self.send_reject(packet_id, authenticator, addr)
                return
            
            if not user.is_active:
                logger.warning(f'User {username} inactive')
                self.send_reject(packet_id, authenticator, addr)
                return
            
            if user.is_expired():
                logger.warning(f'User {username} expired')
                self.send_reject(packet_id, authenticator, addr)
                return
            
            logger.info(f'User {username} authenticated')
            self.send_accept(packet_id, authenticator, addr, user)

    def handle_accounting_request(self, attributes: dict, packet_id: int, authenticator: bytes, addr):
        username = attributes.get('username')
        session_id = attributes.get('session_id')
        
        with self.app.app_context():
            record = RadiusAccounting(
                username=username,
                session_id=session_id,
                acct_status_type=attributes.get('acct_status_type'),
                input_octets=attributes.get('input_octets', 0),
                output_octets=attributes.get('output_octets', 0),
                session_time=attributes.get('session_time', 0),
                timestamp=datetime.utcnow()
            )
            db.session.add(record)
            db.session.commit()
            logger.info(f'Acct saved for {username}')
        
        self.send_accounting_response(packet_id, authenticator, addr)

    def send_accept(self, packet_id: int, authenticator: bytes, addr, user: WifiUser):
        response_authenticator = self.calculate_response_authenticator(
            RADIUS_ACCESS_ACCEPT, packet_id, authenticator
        )
        attributes = self.build_attributes(user)
        response_length = 20 + len(attributes)
        packet = struct.pack('!BBH', RADIUS_ACCESS_ACCEPT, packet_id, response_length)
        packet += response_authenticator + attributes
        self.auth_sock.sendto(packet, addr)

    def send_reject(self, packet_id: int, authenticator: bytes, addr):
        response_authenticator = self.calculate_response_authenticator(
            RADIUS_ACCESS_REJECT, packet_id, authenticator
        )
        response_length = 20
        packet = struct.pack('!BBH', RADIUS_ACCESS_REJECT, packet_id, response_length)
        packet += response_authenticator
        self.auth_sock.sendto(packet, addr)

    def send_accounting_response(self, packet_id: int, authenticator: bytes, addr):
        response_authenticator = self.calculate_response_authenticator(
            RADIUS_ACCOUNTING_RESPONSE, packet_id, authenticator
        )
        response_length = 20
        packet = struct.pack('!BBH', RADIUS_ACCOUNTING_RESPONSE, packet_id, response_length)
        packet += response_authenticator
        self.acct_sock.sendto(packet, addr)

    def build_attributes(self, user: WifiUser) -> bytes:
        attributes = b''
        session_timeout = (user.plan.duration_days * 24 * 3600) if user.plan else 86400
        attri
