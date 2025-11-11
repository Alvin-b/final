from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.models import RadiusAccounting, WifiUser
from app import db
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('accounting', __name__, url_prefix='/api/accounting')

@bp.route('', methods=['GET'])
@jwt_required()
def get_accounting():
    """Get paginated RADIUS accounting records"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    pagination = RadiusAccounting.query.paginate(page=page, per_page=per_page)
    
    records = []
    for rec in pagination.items:
        records.append({
            'id': rec.id,
            'username': rec.username,
            'session_id': rec.session_id,
            'acct_status_type': rec.acct_status_type,
            'bytes_sent': rec.bytes_sent,
            'bytes_received': rec.bytes_received,
            'session_duration': rec.session_duration,
            'timestamp': rec.timestamp.isoformat()
        })
    
    return {
        'records': records,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }, 200

@bp.route('/summary', methods=['GET'])
@jwt_required()
def get_accounting_summary():
    """Get aggregate usage statistics"""
    days = request.args.get('days', 30, type=int)
    
    since = datetime.utcnow() - timedelta(days=days)
    
    records = RadiusAccounting.query.filter(
        RadiusAccounting.timestamp >= since,
        RadiusAccounting.acct_status_type == 'Stop'
    ).all()
    
    total_bytes_sent = sum([r.bytes_sent or 0 for r in records])
    total_bytes_received = sum([r.bytes_received or 0 for r in records])
    total_sessions = len(records)
    unique_users = len(set([r.username for r in records]))
    total_duration = sum([r.session_duration or 0 for r in records])
    
    return {
        'period_days': days,
        'total_bytes_sent_gb': round(total_bytes_sent / (1024 ** 3), 2),
        'total_bytes_received_gb': round(total_bytes_received / (1024 ** 3), 2),
        'total_bytes_gb': round((total_bytes_sent + total_bytes_received) / (1024 ** 3), 2),
        'total_sessions': total_sessions,
        'unique_users': unique_users,
        'total_duration_hours': round(total_duration / 3600, 2),
        'avg_session_duration_minutes': round(total_duration / total_sessions / 60, 2) if total_sessions > 0 else 0
    }, 200

@bp.route('/user/<username>', methods=['GET'])
@jwt_required()
def get_user_accounting(username):
    """Get per-user accounting summary"""
    records = RadiusAccounting.query.filter_by(username=username).all()
    
    if not records:
        return {'error': 'No accounting records found'}, 404
    
    total_bytes_sent = sum([r.bytes_sent or 0 for r in records])
    total_bytes_received = sum([r.bytes_received or 0 for r in records])
    total_duration = sum([r.session_duration or 0 for r in records])
    
    sessions = []
    for rec in records:
        sessions.append({
            'session_id': rec.session_id,
            'acct_status_type': rec.acct_status_type,
            'bytes_sent': rec.bytes_sent,
            'bytes_received': rec.bytes_received,
            'session_duration': rec.session_duration,
            'timestamp': rec.timestamp.isoformat()
        })
    
    return {
        'username': username,
        'total_bytes_sent_mb': round(total_bytes_sent / (1024 ** 2), 2),
        'total_bytes_received_mb': round(total_bytes_received / (1024 ** 2), 2),
        'total_bytes_mb': round((total_bytes_sent + total_bytes_received) / (1024 ** 2), 2),
        'total_sessions': len(records),
        'total_duration_hours': round(total_duration / 3600, 2),
        'sessions': sessions
    }, 200

@bp.route('/session/<session_id>', methods=['GET'])
@jwt_required()
def get_session_details(session_id):
    """Get detailed session information"""
    start_rec = RadiusAccounting.query.filter_by(
        session_id=session_id,
        acct_status_type='Start'
    ).first()
    
    stop_rec = RadiusAccounting.query.filter_by(
        session_id=session_id,
        acct_status_type='Stop'
    ).first()
    
    if not start_rec and not stop_rec:
        return {'error': 'Session not found'}, 404
    
    data = {
        'session_id': session_id,
        'username': start_rec.username if start_rec else stop_rec.username
    }
    
    if start_rec:
        data['start_time'] = start_rec.timestamp.isoformat()
    
    if stop_rec:
        data['stop_time'] = stop_rec.timestamp.isoformat()
        data['bytes_sent'] = stop_rec.bytes_sent
        data['bytes_received'] = stop_rec.bytes_received
        data['session_duration_seconds'] = stop_rec.session_duration
        data['bytes_total_mb'] = round((stop_rec.bytes_sent + stop_rec.bytes_received) / (1024 ** 2), 2)
    
    return data, 200
