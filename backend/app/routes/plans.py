from flask import Blueprint, request, jsonify
from app import db
from app.models import WifiPlan
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('plans', __name__, url_prefix='/api/plans')

@bp.route('', methods=['GET'])
def get_plans():
    """Get all WiFi plans"""
    try:
        plans = WifiPlan.query.all()
        return jsonify({
            'success': True,
            'plans': [{
                'id': plan.id,
                'name': plan.name,
                'description': plan.description,
                'price': plan.price,
                'bandwidth_limit': plan.bandwidth_limit,
                'duration_days': plan.duration_days,
                'daily_limit': plan.daily_limit,
                'is_active': plan.is_active,
                'created_at': plan.created_at.isoformat()
            } for plan in plans]
        }), 200
    except Exception as e:
        logger.error(f"Error getting plans: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('', methods=['POST'])
@jwt_required()
def create_plan():
    """Create new WiFi plan"""
    try:
        admin_id = get_jwt_identity()
        data = request.get_json()
        
        required_fields = ['name', 'price', 'duration_days']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'message': 'Missing required fields'}), 400
        
        plan = WifiPlan(
            name=data['name'],
            description=data.get('description', ''),
            price=data['price'],
            bandwidth_limit=data.get('bandwidth_limit'),
            duration_days=data['duration_days'],
            daily_limit=data.get('daily_limit')
        )
        
        db.session.add(plan)
        db.session.commit()
        
        logger.info(f"Created plan: {plan.id}")
        return jsonify({
            'success': True,
            'message': 'Plan created successfully',
            'plan_id': plan.id
        }), 201
    except Exception as e:
        logger.error(f"Error creating plan: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/<plan_id>', methods=['PUT'])
@jwt_required()
def update_plan(plan_id):
    """Update WiFi plan"""
    try:
        admin_id = get_jwt_identity()
        plan = WifiPlan.query.get(plan_id)
        
        if not plan:
            return jsonify({'success': False, 'message': 'Plan not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            plan.name = data['name']
        if 'description' in data:
            plan.description = data['description']
        if 'price' in data:
            plan.price = data['price']
        if 'bandwidth_limit' in data:
            plan.bandwidth_limit = data['bandwidth_limit']
        if 'duration_days' in data:
            plan.duration_days = data['duration_days']
        if 'daily_limit' in data:
            plan.daily_limit = data['daily_limit']
        if 'is_active' in data:
            plan.is_active = data['is_active']
        
        db.session.commit()
        logger.info(f"Updated plan: {plan_id}")
        
        return jsonify({'success': True, 'message': 'Plan updated successfully'}), 200
    except Exception as e:
        logger.error(f"Error updating plan: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/<plan_id>', methods=['DELETE'])
@jwt_required()
def delete_plan(plan_id):
    """Delete WiFi plan"""
    try:
        admin_id = get_jwt_identity()
        plan = WifiPlan.query.get(plan_id)
        
        if not plan:
            return jsonify({'success': False, 'message': 'Plan not found'}), 404
        
        db.session.delete(plan)
        db.session.commit()
        logger.info(f"Deleted plan: {plan_id}")
        
        return jsonify({'success': True, 'message': 'Plan deleted successfully'}), 200
    except Exception as e:
        logger.error(f"Error deleting plan: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500
