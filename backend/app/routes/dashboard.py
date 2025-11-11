from flask import Blueprint, request, jsonify
from app import db
from app.models import WifiUser, Payment, WifiPlan
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        admin_id = get_jwt_identity()
        
        total_users = WifiUser.query.count()
        active_users = WifiUser.query.filter_by(is_active=True).count()
        
        active_users_not_expired = WifiUser.query.filter(
            WifiUser.is_active == True,
            WifiUser.expiry_date > datetime.utcnow()
        ).count()
        
        total_plans = WifiPlan.query.count()
        
        total_revenue = db.session.query(func.sum(Payment.amount)).filter_by(status='completed').scalar() or 0
        completed_payments = Payment.query.filter_by(status='completed').count()
        pending_payments = Payment.query.filter_by(status='pending').count()
        failed_payments = Payment.query.filter_by(status='failed').count()
        
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        daily_revenue = db.session.query(
            func.date(Payment.completed_at),
            func.sum(Payment.amount)
        ).filter(
            Payment.status == 'completed',
            Payment.completed_at >= thirty_days_ago
        ).group_by(func.date(Payment.completed_at)).all()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_users': total_users,
                'active_users': active_users_not_expired,
                'total_plans': total_plans,
                'total_revenue': float(total_revenue),
                'completed_payments': completed_payments,
                'pending_payments': pending_payments,
                'failed_payments': failed_payments,
                'daily_revenue': [{
                    'date': str(day),
                    'amount': float(amount)
                } for day, amount in daily_revenue]
            }
        }), 200
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@bp.route('/active-users', methods=['GET'])
@jwt_required()
def get_active_users():
    """Get active users list"""
    try:
        admin_id = get_jwt_identity()
        
        users = WifiUser.query.filter(
            WifiUser.is_active == True,
            WifiUser.expiry_date > datetime.utcnow()
        ).all()
        
        return jsonify({
            'success': True,
            'active_users': [{
                'id': user.id,
                'username': user.username,
                'plan': user.plan.name,
                'expiry_date': user.expiry_date.isoformat(),
                'data_used': user.data_used
            } for user in users]
        }), 200
    except Exception as e:
        logger.error(f"Error getting active users: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
