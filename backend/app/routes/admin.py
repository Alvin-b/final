from flask import Blueprint, request, jsonify
from app import db
from app.models import MikroTikStation, PaymentMethodConfig, Admin
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('admin', __name__, url_prefix='/api/admin')


# ============= MikroTik Station Management =============

@bp.route('/stations', methods=['GET'])
@jwt_required()
def get_stations():
    """Get all MikroTik stations"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        stations = MikroTikStation.query.all()
        return jsonify({
            'success': True,
            'stations': [station.to_dict() for station in stations]
        }), 200
    except Exception as e:
        logger.error(f"Error getting stations: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/stations', methods=['POST'])
@jwt_required()
def create_station():
    """Create a new MikroTik station"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        data = request.get_json()
        
        required = ['name', 'ip_address', 'username', 'password']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400

        existing = MikroTikStation.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({'success': False, 'message': 'Station name already exists'}), 400

        station_count = MikroTikStation.query.count()
        is_default = data.get('is_default', station_count == 0)

        if is_default:
            MikroTikStation.query.update({'is_default': False})

        station = MikroTikStation(
            name=data['name'],
            ip_address=data['ip_address'],
            username=data['username'],
            password=data['password'],
            port=data.get('port', 8728),
            use_ssl=data.get('use_ssl', False),
            profile_name=data.get('profile_name', 'default'),
            identity=data.get('identity'),
            is_active=data.get('is_active', True),
            is_default=is_default
        )

        db.session.add(station)
        db.session.commit()

        logger.info(f"New MikroTik station created: {station.name}")
        return jsonify({
            'success': True,
            'message': 'Station created successfully',
            'station': station.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating station: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/stations/<station_id>', methods=['GET'])
@jwt_required()
def get_station(station_id):
    """Get a specific MikroTik station"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        station = MikroTikStation.query.get(station_id)
        if not station:
            return jsonify({'success': False, 'message': 'Station not found'}), 404

        return jsonify({
            'success': True,
            'station': station.to_dict(include_password=True)
        }), 200
    except Exception as e:
        logger.error(f"Error getting station: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/stations/<station_id>', methods=['PUT'])
@jwt_required()
def update_station(station_id):
    """Update a MikroTik station"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        station = MikroTikStation.query.get(station_id)
        if not station:
            return jsonify({'success': False, 'message': 'Station not found'}), 404

        data = request.get_json()

        if 'name' in data:
            existing = MikroTikStation.query.filter_by(name=data['name']).first()
            if existing and existing.id != station_id:
                return jsonify({'success': False, 'message': 'Station name already exists'}), 400
            station.name = data['name']

        if 'ip_address' in data:
            station.ip_address = data['ip_address']
        if 'username' in data:
            station.username = data['username']
        if 'password' in data:
            station.password = data['password']
        if 'port' in data:
            station.port = data['port']
        if 'use_ssl' in data:
            station.use_ssl = data['use_ssl']
        if 'profile_name' in data:
            station.profile_name = data['profile_name']
        if 'identity' in data:
            station.identity = data['identity']
        if 'is_active' in data:
            station.is_active = data['is_active']

        if 'is_default' in data and data['is_default']:
            MikroTikStation.query.update({'is_default': False})
            station.is_default = True

        station.updated_at = datetime.utcnow()
        db.session.commit()

        logger.info(f"MikroTik station updated: {station.name}")
        return jsonify({
            'success': True,
            'message': 'Station updated successfully',
            'station': station.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating station: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/stations/<station_id>', methods=['DELETE'])
@jwt_required()
def delete_station(station_id):
    """Delete a MikroTik station"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        station = MikroTikStation.query.get(station_id)
        if not station:
            return jsonify({'success': False, 'message': 'Station not found'}), 404

        if MikroTikStation.query.count() <= 1:
            return jsonify({'success': False, 'message': 'Cannot delete the last station'}), 400

        if station.is_default:
            other_station = MikroTikStation.query.filter(MikroTikStation.id != station_id).first()
            if other_station:
                other_station.is_default = True

        station_name = station.name
        db.session.delete(station)
        db.session.commit()

        logger.info(f"MikroTik station deleted: {station_name}")
        return jsonify({
            'success': True,
            'message': 'Station deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting station: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/stations/<station_id>/test', methods=['POST'])
@jwt_required()
def test_station_connection(station_id):
    """Test connection to MikroTik station"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        station = MikroTikStation.query.get(station_id)
        if not station:
            return jsonify({'success': False, 'message': 'Station not found'}), 404

        from app.services.mikrotik_service import MikroTikService
        service = MikroTikService(station)
        
        try:
            connection_status = service.test_connection()
            station.connection_status = 'active' if connection_status else 'failed'
            station.last_connection_test = datetime.utcnow()
            
            try:
                version = service.


# ============= Payment Method Management =============

@bp.route('/payment-methods', methods=['GET'])
@jwt_required()
def get_payment_methods():
    """Get all payment methods"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        methods = PaymentMethodConfig.query.all()
        return jsonify({
            'success': True,
            'payment_methods': [method.to_dict() for method in methods]
        }), 200
    except Exception as e:
        logger.error(f"Error getting payment methods: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods', methods=['POST'])
@jwt_required()
def create_payment_method():
    """Create a new payment method (Paybill or Till)"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        data = request.get_json()

        required = ['method_type', 'name']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400

        if data['method_type'] not in ['paybill', 'till']:
            return jsonify({'success': False, 'message': 'Invalid method_type. Must be "paybill" or "till"'}), 400

        # Validate method-specific fields
        if data['method_type'] == 'paybill':
            if not all(field in data for field in ['paybill_number', 'account_reference']):
                return jsonify({'success': False, 'message': 'Paybill requires paybill_number and account_reference'}), 400
        elif data['method_type'] == 'till':
            if 'till_number' not in data:
                return jsonify({'success': False, 'message': 'Till requires till_number'}), 400

        method_count = PaymentMethodConfig.query.filter_by(method_type=data['method_type']).count()
        is_default = data.get('is_default', method_count == 0)

        if is_default:
            PaymentMethodConfig.query.filter_by(method_type=data['method_type']).update({'is_default': False})

        payment_method = PaymentMethodConfig(
            method_type=data['method_type'],
            name=data['name'],
            paybill_number=data.get('paybill_number'),
            account_reference=data.get('account_reference'),
            till_number=data.get('till_number'),
            description=data.get('description'),
            is_active=data.get('is_active', True),
            is_default=is_default
        )

        db.session.add(payment_method)
        db.session.commit()

        logger.info(f"New payment method created: {payment_method.name}")
        return jsonify({
            'success': True,
            'message': 'Payment method created successfully',
            'payment_method': payment_method.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating payment method: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods/<method_id>', methods=['GET'])
@jwt_required()
def get_payment_method(method_id):
    """Get a specific payment method"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        method = PaymentMethodConfig.query.get(method_id)
        if not method:
            return jsonify({'success': False, 'message': 'Payment method not found'}), 404

        return jsonify({
            'success': True,
            'payment_method': method.to_dict()
        }), 200
    except Exception as e:
        logger.error(f"Error getting payment method: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods/<method_id>', methods=['PUT'])
@jwt_required()
def update_payment_method(method_id):
    """Update a payment method"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        method = PaymentMethodConfig.query.get(method_id)
        if not method:
            return jsonify({'success': False, 'message': 'Payment method not found'}), 404

        data = request.get_json()

        if 'name' in data:
            method.name = data['name']
        if 'description' in data:
            method.description = data['description']

        # Update method-specific fields
        if method.method_type == 'paybill':
            if 'paybill_number' in data:
                method.paybill_number = data['paybill_number']
            if 'account_reference' in data:
                method.account_reference = data['account_reference']
        elif method.method_type == 'till':
            if 'till_number' in data:
                method.till_number = data['till_number']

        if 'is_active' in data:
            method.is_active = data['is_active']

        if 'is_default' in data and data['is_default']:
            PaymentMethodConfig.query.filter_by(method_type=method.method_type).update({'is_default': False})
            method.is_default = True

        method.updated_at = datetime.utcnow()
        db.session.commit()

        logger.info(f"Payment method updated: {method.name}")
        return jsonify({
            'success': True,
            'message': 'Payment method updated successfully',
            'payment_method': method.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating payment method: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods/<method_id>', methods=['DELETE'])
@jwt_required()
def delete_payment_method(method_id):
    """Delete a payment method"""
    try:
        admin_id = get_jwt_identity()
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403

        method = PaymentMethodConfig.query.get(method_id)
        if not method:
            return jsonify({'success': False, 'message': 'Payment method not found'}), 404

        # Ensure at least one method of this type exists
        count = PaymentMethodConfig.query.filter_by(method_type=method.method_type).count()
        if count <= 1:
            return jsonify({'success': False, 'message': f'Cannot delete the last {method.method_type} method'}), 400

        if method.is_default:
            other_method = PaymentMethodConfig.query.filter(
                PaymentMethodConfig.id != method_id,
                PaymentMethodConfig.method_type == method.method_type
            ).first()
            if other_method:
                other_method.is_default = True

        method_name = method.name
        db.session.delete(method)
        db.session.commit()

        logger.info(f"Payment method deleted: {method_name}")
        return jsonify({
            'success': True,
            'message': 'Payment method deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting payment method: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


# ============= Public Endpoints (No Authentication) =============

@bp.route('/stations/public/active', methods=['GET'])
def get_active_stations():
    """Get all active stations (public endpoint)"""
    try:
        stations = MikroTikStation.query.filter_by(is_active=True).all()
        return jsonify({
            'success': True,
            'stations': [station.to_dict() for station in stations]
        }), 200
    except Exception as e:
        logger.error(f"Error getting active stations: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/stations/public/default', methods=['GET'])
def get_default_station():
    """Get default station (public endpoint)"""
    try:
        station = MikroTikStation.query.filter_by(is_default=True, is_active=True).first()
        if not station:
            return jsonify({'success': False, 'message': 'No default station configured'}), 404

        return jsonify({
            'success': True,
            'station': station.to_dict()
        }), 200
    except Exception as e:
        logger.error(f"Error getting default station: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods/public/active', methods=['GET'])
def get_active_payment_methods():
    """Get all active payment methods (public endpoint)"""
    try:
        methods = PaymentMethodConfig.query.filter_by(is_active=True).all()
        return jsonify({
            'success': True,
            'payment_methods': [method.to_dict() for method in methods]
        }), 200
    except Exception as e:
        logger.error(f"Error getting active payment methods: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods/public/default', methods=['GET'])
def get_default_payment_method():
    """Get default payment method (public endpoint)"""
    try:
        method = PaymentMethodConfig.query.filter_by(is_default=True, is_active=True).first()
        if not method:
            return jsonify({'success': False, 'message': 'No default payment method configured'}), 404

        return jsonify({
            'success': True,
            'payment_method': method.to_dict()
        }), 200
    except Exception as e:
        logger.error(f"Error getting default payment method: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/payment-methods/public/by-type/<method_type>', methods=['GET'])
def get_payment_methods_by_type(method_type):
    """Get active payment methods by type (paybill or till) - public endpoint"""
    try:
        if method_type not in ['paybill', 'till']:
            return jsonify({'success': False, 'message': 'Invalid method_type'}), 400

        methods = PaymentMethodConfig.query.filter_by(method_type=method_type, is_active=True).all()
        return jsonify({
            'success': True,
            'payment_methods': [method.to_dict() for method in methods]
        }), 200
    except Exception as e:
        logger.error(f"Error getting payment methods: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
