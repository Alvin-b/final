from flask import Blueprint, request, jsonify
from app import db
from app.models import Payment
from app.services.payment_service import PaymentService
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('payments', __name__, url_prefix='/api/payments')
payment_service = PaymentService()

@bp.route('', methods=['GET'])
@jwt_required()
def get_payments():
    """Get all payments"""
    try:
        admin_id = get_jwt_identity()
        payments = Payment.query.all()
        return jsonify({
            'success': True,
            'payments': [{
                'id': payment.id,
                'user_id': payment.user_id,
                'phone_number': payment.phone_number,
                'amount': payment.amount,
                'status': payment.status,
                'created_at': payment.created_at.isoformat(),
                'completed_at': payment.completed_at.isoformat() if payment.completed_at else None
            } for payment in payments]
        }), 200
    except Exception as e:
        logger.error(f"Error getting payments: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/<user_id>/initiate/<plan_id>', methods=['POST'])
def initiate_payment(user_id, plan_id):
    """Initiate payment for user"""
    try:
        result = payment_service.initiate_payment(user_id, plan_id)
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
    except Exception as e:
        logger.error(f"Error initiating payment: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/callback', methods=['POST'])
def payment_callback():
    """Handle M-Pesa payment callback"""
    try:
        callback_data = request.get_json()
        logger.info(f"Payment callback received: {callback_data}")
        result = payment_service.handle_payment_callback(callback_data)
        return jsonify({'success': result}), 200
    except Exception as e:
        logger.error(f"Error handling callback: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/c2b/register', methods=['POST'])
@jwt_required()
def register_c2b():
    try:
        data = request.get_json() or {}
        result = payment_service.register_c2b_urls(
            validation_url=data.get('validation_url'),
            confirmation_url=data.get('confirmation_url'),
            response_type=data.get('response_type', 'Completed'),
            short_code=data.get('short_code')
        )
        status = 200 if result['success'] else 400
        return jsonify(result), status
    except Exception as e:
        logger.error(f"Error registering C2B URLs: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/c2b/simulate', methods=['POST'])
@jwt_required()
def simulate_c2b():
    try:
        data = request.get_json() or {}
        required = ['amount', 'msisdn']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        result = payment_service.simulate_c2b_payment(
            data['amount'],
            data['msisdn'],
            data.get('bill_ref_number', ''),
            data.get('command_id'),
            data.get('short_code')
        )
        status = 200 if result['success'] else 400
        return jsonify(result), status
    except Exception as e:
        logger.error(f"Error simulating C2B payment: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/b2c', methods=['POST'])
@jwt_required()
def initiate_b2c():
    try:
        data = request.get_json() or {}
        required = ['phone_number', 'amount']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        result = payment_service.initiate_b2c_payment(
            data['phone_number'],
            data['amount'],
            data.get('remarks', 'Payment disbursement'),
            data.get('command_id', 'BusinessPayment'),
            data.get('occasion')
        )
        status = 200 if result['success'] else 400
        return jsonify(result), status
    except Exception as e:
        logger.error(f"Error initiating B2C payment: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
