from flask import Blueprint, request, jsonify, render_template
from app import db
from app.models import WifiPlan, WifiUser
from app.services.user_service import UserService
from app.services.payment_service import PaymentService
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('captive_portal', __name__, url_prefix='')
user_service = UserService()
payment_service = PaymentService()

@bp.route('/', methods=['GET'])
def captive_portal():
    """Captive portal login page"""
    return render_template('captive_portal.html')

@bp.route('/api/captive/plans', methods=['GET'])
def get_captive_plans():
    """Get plans for captive portal"""
    try:
        plans = WifiPlan.query.filter_by(is_active=True).all()
        
        return jsonify({
            'success': True,
            'plans': [{
                'id': plan.id,
                'name': plan.name,
                'description': plan.description,
                'price': plan.price,
                'duration_days': plan.duration_days,
                'bandwidth_limit': plan.bandwidth_limit
            } for plan in plans]
        }), 200
    except Exception as e:
        logger.error(f"Error getting captive plans: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/api/captive/register', methods=['POST'])
def captive_register():
    """Register user from captive portal"""
    try:
        data = request.get_json()
        
        required_fields = ['username', 'password', 'phone_number', 'plan_id']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        result = user_service.create_user(
            username=data['username'],
            password=data['password'],
            phone_number=data['phone_number'],
            plan_id=data['plan_id'],
            email=data.get('email')
        )
        
        if result['success']:
            payment_result = payment_service.initiate_payment(result['user_id'], data['plan_id'])
            
            return jsonify({
                'success': True,
                'message': 'Registration successful',
                'user_id': result['user_id'],
                'payment_info': payment_result
            }), 201
        else:
            return jsonify(result), 400
    except Exception as e:
        logger.error(f"Error registering user: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/api/captive/login', methods=['POST'])
def captive_login():
    """User login from captive portal"""
    try:
        data = request.get_json()
        
        if not data.get('username') or not data.get('password'):
            return jsonify({'success': False, 'message': 'Missing credentials'}), 400
        
        user = WifiUser.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
        
        if not user.is_active or user.is_expired():
            return jsonify({'success': False, 'message': 'Account inactive or expired'}), 403
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'plan': user.plan.name,
                'expiry_date': user.expiry_date.isoformat()
            }
        }), 200
    except Exception as e:
        logger.error(f"Error logging in user: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
