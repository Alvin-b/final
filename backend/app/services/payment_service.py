from app import db
from app.models import Payment, WifiUser, WifiPlan, PaymentMethodConfig
from app.services.daraja_service import DarajaService
from app.services.user_service import UserService
from datetime import datetime
import logging
import uuid

logger = logging.getLogger(__name__)

class PaymentService:
    def __init__(self):
        self.user_service = UserService()

    def initiate_payment(self, user_id, plan_id):
        """Initiate M-Pesa payment"""
        try:
            user = WifiUser.query.get(user_id)
            if not user:
                return {'success': False, 'message': 'User not found'}

            plan = WifiPlan.query.get(plan_id)
            if not plan:
                return {'success': False, 'message': 'Plan not found'}

            # Get default payment method
            payment_method = PaymentMethodConfig.query.filter_by(
                is_default=True,
                is_active=True
            ).first()

            if not payment_method:
                return {'success': False, 'message': 'No payment method configured'}

            checkout_request_id = str(uuid.uuid4())

            payment = Payment(
                user_id=user_id,
                amount=plan.price,
                phone_number=user.phone_number,
                checkout_request_id=checkout_request_id,
                status='pending'
            )

            db.session.add(payment)
            db.session.commit()

            # Initialize Daraja service with payment method config
            daraja = DarajaService(payment_method=payment_method)
            
            result = daraja.initiate_stk_push(
                user.phone_number,
                plan.price,
                checkout_request_id
            )

            if result:
                payment.merchant_request_id = result.get('merchant_request_id')
                payment.mpesa_response = result
                db.session.commit()
                logger.info(f"Payment initiated for user {user_id}: {payment.id}")
                return {
                    'success': True,
                    'message': 'Payment initiated',
                    'payment_id': payment.id,
                    'checkout_request_id': checkout_request_id
                }
            else:
                payment.status = 'failed'
                db.session.commit()
                return {'success': False, 'message': 'Failed to initiate payment'}
        except Exception as e:
            logger.error(f"Error initiating payment: {str(e)}")
            db.session.rollback()
            return {'success': False, 'message': str(e)}

    def handle_payment_callback(self, callback_data):
        """Handle M-Pesa payment callback"""
        try:
            result_code = callback_data.get('Body', {}).get('stkCallback', {}).get('ResultCode')
            checkout_request_id = callback_data.get('Body', {}).get('stkCallback', {}).get('CheckoutRequestID')

            payment = Payment.query.filter_by(checkout_request_id=checkout_request_id).first()
            if not payment:
                logger.error(f"Payment record not found for {checkout_request_id}")
                return False

            if result_code == 0:
                payment.status = 'completed'
                payment.completed_at = datetime.utcnow()
                payment.mpesa_response = callback_data

                result = self.user_service.renew_user(payment.user_id, payment.user.plan_id)

                if result['success']:
                    db.session.commit()
                    logger.info(f"Payment completed and user renewed: {payment.user_id}")
                    return True
            else:
                payment.status = 'failed'
                payment.mpesa_response = callback_data
                db.session.commit()
                logger.error(f"Payment failed with code {result_code}: {checkout_request_id}")

            return result_code == 0
        except Exception as e:
            logger.error(f"Error handling payment callback: {str(e)}")
            db.session.rollback()
            return False

    def register_c2b_urls(self, validation_url=None, confirmation_url=None, response_type='Completed', short_code=None):
        try:
            daraja = DarajaService()
            result = daraja.register_c2b_urls(validation_url, confirmation_url, response_type, short_code)
            if result:
                return {'success': True, 'data': result}
            return {'success': False, 'message': 'Failed to register C2B URLs'}
        except Exception as e:
            logger.error(f"Error registering C2B URLs: {str(e)}")
            return {'success': False, 'message': str(e)}

    def simulate_c2b_payment(self, amount, msisdn, bill_ref_number='', command_id=None, short_code=None):
        try:
            daraja = DarajaService()
            result = daraja.simulate_c2b_payment(amount, msisdn, bill_ref_number, command_id, short_code)
            if result:
                return {'success': True, 'data': result}
            return {'success': False, 'message': 'Failed to simulate C2B payment'}
        except Exception as e:
            logger.error(f"Error simulating C2B payment: {str(e)}")
            return {'success': False, 'message': str(e)}

    def initiate_b2c_payment(self, phone_number, amount, remarks='Payment disbursement', command_id='BusinessPayment', occasion=None):
        try:
            daraja = DarajaService()
            result = daraja.initiate_b2c_payment(phone_number, amount, remarks, command_id, occasion)
            if result:
                return {'success': True, 'data': result}
            return {'success': False, 'message': 'Failed to initiate B2C payment'}
        except Exception as e:
            logger.error(f"Error initiating B2C payment: {str(e)}")
            return {'success': False, 'message': str(e)}
