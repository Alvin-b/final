from flask import Blueprint, request, jsonify
from app import db
from app.models import WifiUser
from app.services.user_service import UserService
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('users', __name__, url_prefix='/api/users')
user_service = UserService()

@bp.route('', methods=['GET'])
@jwt_required()
def get_users():
    """Get all WiFi users"""
    try:
        admin_id = get_jwt_identity()
        users = WifiUser.query.all()
        
        return jsonify({
            'success': True,
            'users': [{
                'id': user.id,
                'username': user.username,
                'phone_number': user.phone_number,
                'email': user.email,
                'plan_id': user.plan_id,
                'plan_name': user.plan.name,
                'is_active': user.is_active,
                'activation_date': user.activation_date.isoformat() if user.activation_date else None,
                'expiry_date': user.expiry_date.isoformat() if user.expiry_date else None,
                'data_used': user.data_used,
                'is_expired': user.is_expired()
            } for user in users]
        }), 200
    except Exception as e:
        logger.error(f"Error getting users: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/<user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Get user details"""
    try:
        admin_id = get_jwt_identity()
        user = WifiUser.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        stats = user_service.get_user_stats(user_id)
        
        return jsonify({
            'success': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'phone_number': user.phone_number,
                'email': user.email,
                'plan': {
                    'id': user.plan.id,
                    'name': user.plan.name,
                    'price': user.plan.price
                },
                'is_active': user.is_active,
                'activation_date': user.activation_date.isoformat() if user.activation_date else None,
                'expiry_date': user.expiry_date.isoformat() if user.expiry_date else None,
                'stats': stats
            }
        }), 200
    except Exception as e:
        logger.error(f"Error getting user: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/<user_id>/disable', methods=['POST'])
@jwt_required()
def disable_user(user_id):
    """Disable user"""
    try:
        admin_id = get_jwt_identity()
        result = user_service.disable_user(user_id)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
    except Exception as e:
        logger.error(f"Error disabling user: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/<user_id>/stats', methods=['GET'])
@jwt_required()
def get_user_stats(user_id):
    """Get user statistics"""
    try:
        admin_id = get_jwt_identity()
        stats = user_service.get_user_stats(user_id)
        
        if stats:
            return jsonify({'success': True, 'stats': stats}), 200
        else:
            return jsonify({'success': False, 'message': 'Failed to get stats'}), 500
    except Exception as e:
        logger.error(f"Error getting user stats: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
