from flask import Blueprint, request, jsonify
from app import db
from app.models import Admin
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/register', methods=['POST'])
def register():
    """Admin registration"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        if Admin.query.filter_by(email=data['email']).first():
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        admin = Admin(
            email=data['email'],
            full_name=data.get('full_name', '')
        )
        admin.set_password(data['password'])
        
        db.session.add(admin)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Registration successful'}), 201
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/login', methods=['POST'])
def login():
    """Admin login"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'success': False, 'message': 'Missing credentials'}), 400
        
        admin = Admin.query.filter_by(email=data['email']).first()
        
        if not admin or not admin.check_password(data['password']):
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
        
        access_token = create_access_token(identity=admin.id)
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'access_token': access_token,
            'admin': {
                'id': admin.id,
                'email': admin.email,
                'full_name': admin.full_name
            }
        }), 200
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_admin():
    """Get current admin info"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        
        if not admin:
            return jsonify({'success': False, 'message': 'Admin not found'}), 404
        
        return jsonify({
            'success': True,
            'admin': {
                'id': admin.id,
                'email': admin.email,
                'full_name': admin.full_name
            }
        }), 200
    except Exception as e:
        logger.error(f"Error getting admin info: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
