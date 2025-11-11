import requests
import base64
import json
from datetime import datetime, timedelta
from flask import current_app
import logging

logger = logging.getLogger(__name__)

class DarajaService:
    BASE_URL = "https://sandbox.safaricom.co.ke"

    def __init__(self, payment_method=None):
        """Initialize Daraja service with optional payment method config"""
        self.access_token = None
        self.token_expires_at = None
        self.payment_method = payment_method

    def _get_payment_method_config(self):
        """Get payment method config from parameter or database"""
        if self.payment_method:
            return self.payment_method
        from app.models import PaymentMethodConfig
        method = PaymentMethodConfig.query.filter_by(
            method_type='paybill',
            is_default=True,
            is_active=True
        ).first()
        if not method:
            raise ValueError("No default payment method configured")
        self.payment_method = method
        return method

    def _get_paybill_number(self):
        if self.payment_method and getattr(self.payment_method, 'paybill_number', None):
            return self.payment_method.paybill_number
        try:
            method = self._get_payment_method_config()
            if getattr(method, 'paybill_number', None):
                return method.paybill_number
        except ValueError:
            pass
        return current_app.config.get('DARAJA_BUSINESS_SHORT_CODE')

    def get_access_token(self):
        """Get access token from Daraja API"""
        try:
            if self.access_token and datetime.utcnow() < self.token_expires_at:
                return self.access_token
            url = f"{self.BASE_URL}/oauth/v1/generate?grant_type=client_credentials"
            auth = base64.b64encode(
                f"{current_app.config['DARAJA_CONSUMER_KEY']}:{current_app.config['DARAJA_CONSUMER_SECRET']}".encode()
            ).decode()
            headers = {
                'Authorization': f'Basic {auth}',
                'Content-Type': 'application/json'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            self.access_token = data['access_token']
            self.token_expires_at = datetime.utcnow() + timedelta(seconds=data['expires_in'] - 60)
            logger.info("Successfully obtained Daraja access token")
            return self.access_token
        except Exception as e:
            logger.error(f"Failed to get Daraja access token: {str(e)}")
            return None

    def initiate_stk_push(self, phone_number, amount, checkout_request_id):
        """Initiate STK Push payment"""
        try:
            token = self.get_access_token()
            if not token:
                return None
            method = self._get_payment_method_config()
            if method.method_type != 'paybill':
                raise ValueError("Payment method must be paybill for STK Push")
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            password = base64.b64encode(
                f"{method.paybill_number}{current_app.config['DARAJA_PASSKEY']}{timestamp}".encode()
            ).decode()
            url = f"{self.BASE_URL}/mpesa/stkpush/v1/processrequest"
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            payload = {
                'BusinessShortCode': method.paybill_number,
                'Password': password,
                'Timestamp': timestamp,
                'TransactionType': 'CustomerPayBillOnline',
                'Amount': int(amount),
                'PartyA': phone_number,
                'PartyB': method.paybill_number,
                'PhoneNumber': phone_number,
                'CallBackURL': current_app.config['DARAJA_CALLBACK_URL'],
                'AccountReference': method.account_reference,
                'TransactionDesc': 'WiFi Service Payment'
            }
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            logger.info(f"STK Push initiated: {data}")
            return {
                'checkout_request_id': data.get('CheckoutRequestID'),
                'merchant_request_id': data.get('MerchantRequestID'),
                'response_code': data.get('ResponseCode'),
                'response_description': data.get('ResponseDescription')
            }
        except Exception as e:
            logger.error(f"Failed to initiate STK Push: {str(e)}")
            return None

    def query_payment_status(self, checkout_request_id):
        """Query payment status"""
        try:
            token = self.get_access_token()
            if not token:
                return None
            method = self._get_payment_method_config()
            if method.method_type != 'paybill':
                raise ValueError("Payment method must be paybill for query")
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            password = base64.b64encode(
                f"{method.paybill_number}{current_app.config['DARAJA_PASSKEY']}{timestamp}".encode()
            ).decode()
            url = f"{self.BASE_URL}/mpesa/stkpushquery/v1/query"
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            payload = {
                'BusinessShortCode': method.paybill_number,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data
        except Exception as e:
            logger.error(f"Failed to query payment status: {str(e)}")
            return None

    def register_c2b_urls(self, validation_url=None, confirmation_url=None, response_type='Completed', short_code=None):
        try:
            token = self.get_access_token()
            if not token:
                return None
            shortcode = short_code or self._get_paybill_number()
            if not shortcode:
                raise ValueError("Short code not configured")
            url = f"{self.BASE_URL}/mpesa/c2b/v1/registerurl"
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            payload = {
                'ShortCode': shortcode,
                'ResponseType': response_type,
                'ConfirmationURL': confirmation_url or current_app.config.get('DARAJA_C2B_CONFIRMATION_URL'),
                'ValidationURL': validation_url or current_app.config.get('DARAJA_C2B_VALIDATION_URL')
            }
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            logger.info(f"C2B URLs registered: {data}")
            return data
        except Exception as e:
            logger.error(f"Failed to register C2B URLs: {str(e)}")
            return None

    def simulate_c2b_payment(self, amount, msisdn, bill_ref_number='', command_id=None, short_code=None):
        try:
            token = self.get_access_token()
            if not token:
                return None
            shortcode = short_code or self._get_paybill_number()
            if not shortcode:
                raise ValueError("Short code not configured")
            cmd_id = command_id or current_app.config.get('DARAJA_C2B_COMMAND_ID', 'CustomerPayBillOnline')
            url = f"{self.BASE_URL}/mpesa/c2b/v1/simulate"
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            payload = {
                'ShortCode': shortcode,
                'CommandID': cmd_id,
                'Amount': int(amount),
                'Msisdn': msisdn,
                'BillRefNumber': bill_ref_number or ''
            }
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            logger.info(f"C2B simulation response: {data}")
            return data
        except Exception as e:
            logger.error(f"Failed to simulate C2B payment: {str(e)}")
            return None

    def initiate_b2c_payment(self, phone_number, amount, remarks='Payment disbursement', command_id='BusinessPayment', occasion=None):
        try:
            token = self.get_access_token()
            if not token:
                return None
            shortcode = self._get_paybill_number()
            if not shortcode:
                raise ValueError("Business short code not configured")
            initiator = current_app.config.get('DARAJA_INITIATOR_NAME')
            security_credential = current_app.config.get('DARAJA_SECURITY_CREDENTIAL')
            result_url = current_app.config.get('DARAJA_B2C_RESULT_URL')
            timeout_url = current_app.config.get('DARAJA_B2C_TIMEOUT_URL')
            if not all([initiator, security_credential, result_url, timeout_url]):
                raise ValueError("B2C configuration incomplete")
            url = f"{self.BASE_URL}/mpesa/b2c/v1/paymentrequest"
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            payload = {
                'InitiatorName': initiator,
                'SecurityCredential': security_credential,
                'CommandID': command_id,
                'Amount': int(amount),
                'PartyA': shortcode,
                'PartyB': phone_number,
                'Remarks': remarks,
                'QueueTimeOutURL': timeout_url,
                'ResultURL': result_url,
                'Occasion': occasion or ''
            }
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            logger.info(f"B2C payment initiated: {data}")
            return data
        except Exception as e:
            logger.error(f"Failed to initiate B2C payment: {str(e)}")
            return None
