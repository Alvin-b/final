from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.services.mikrotik_service import MikroTikService
from app.models import WifiUser
from app import db
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('hotspot', __name__, url_prefix='/api/hotspot')

@bp.route('/sessions', methods=['GET'])
@jwt_required()
def get_active_sessions():
    """Get all active hotspot sessions"""
    try:
        mikrotik = MikroTikService()
        sessions = mikrotik.get_active_sessions()
        
        return {
            'active_sessions': len(sessions),
            'sessions': sessions
        }, 200
    except Exception as e:
        logger.error(f"Failed to get sessions: {str(e)}")
        return {'error': str(e)}, 500

@bp.route('/user/<username>/provision', methods=['POST'])
@jwt_required()
def provision_user(username):
    """Provision hotspot user"""
    data = request.get_json()
    password = data.get('password')
    
    if not password:
        return {'error': 'Password required'}, 400
    
    # Check if WiFi user exists
    user = WifiUser.query.filter_by(username=username).first()
    if not user:
        return {'error': 'WiFi user not found'}, 404
    
    try:
        mikrotik = MikroTikService()
        result = mikrotik.add_hotspot_user(
            username=username,
            password=password,
            comment=f"Phone: {user.phone_number}"
        )
        
        if result:
            return {'message': 'User provisioned successfully'}, 200
        else:
            return {'error': 'Failed to provision user'}, 500
    except Exception as e:
        logger.error(f"Failed to provision user: {str(e)}")
        return {'error': str(e)}, 500

@bp.route('/user/<username>/disconnect', methods=['POST'])
@jwt_required()
def disconnect_user(username):
    """Force disconnect user"""
    try:
        mikrotik = MikroTikService()
        result = mikrotik.disconnect_user(username)
        
        if result:
            return {'message': 'User disconnected'}, 200
        else:
            return {'error': 'User not in active session'}, 404
    except Exception as e:
        logger.error(f"Failed to disconnect user: {str(e)}")
        return {'error': str(e)}, 500

@bp.route('/user/<username>/limit', methods=['POST'])
@jwt_required()
def set_user_limit(username):
    """Set data/time limits for user"""
    data = request.get_json()
    data_limit_mb = data.get('data_limit_mb')
    time_limit_seconds = data.get('time_limit_seconds')
    
    if not data_limit_mb and not time_limit_seconds:
        return {'error': 'At least one limit required'}, 400
    
    try:
        mikrotik = MikroTikService()
        result = mikrotik.set_user_limit(username, data_limit_mb, time_limit_seconds)
        
        if result:
            return {'message': 'Limits updated successfully'}, 200
        else:
            return {'error': 'User not found'}, 404
    except Exception as e:
        logger.error(f"Failed to set limits: {str(e)}")
        return {'error': str(e)}, 500

@bp.route('/user/<username>/disable', methods=['POST'])
@jwt_required()
def disable_hotspot_user(username):
    """Disable hotspot user"""
    try:
        mikrotik = MikroTikService()
        result = mikrotik.disable_hotspot_user(username)
        
        if result:
            return {'message': 'User disabled'}, 200
        else:
            return {'error': 'User not found'}, 404
    except Exception as e:
        logger.error(f"Failed to disable user: {str(e)}")
        return {'error': str(e)}, 500

@bp.route('/user/<username>/enable', methods=['POST'])
@jwt_required()
def enable_hotspot_user(username):
    """Enable hotspot user"""
    try:
        mikrotik = MikroTikService()
        result = mikrotik.enable_hotspot_user(username)
        
        if result:
            return {'message': 'User enabled'}, 200
        else:
            return {'error': 'User not found'}, 404
    except Exception as e:
        logger.error(f"Failed to enable user: {str(e)}")
        return {'error': str(e)}, 500
