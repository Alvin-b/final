from flask import Blueprint, jsonify
from app import db
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('health', __name__, url_prefix='/api')

@bp.route('/health', methods=['GET'])
def health_check():
    """Liveness probe - application is running"""
    return {
        'status': 'healthy',
        'service': 'WiFi Management System API'
    }, 200

@bp.route('/readiness', methods=['GET'])
def readiness_check():
    """Readiness probe - database is accessible"""
    try:
        db.session.execute('SELECT 1')
        return {
            'status': 'ready',
            'database': 'connected'
        }, 200
    except Exception as e:
        logger.error(f"Database connection failed: {str(e)}")
        return {
            'status': 'not_ready',
            'database': 'disconnected',
            'error': str(e)
        }, 503
