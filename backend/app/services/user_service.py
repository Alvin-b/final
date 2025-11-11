from app import db
from app.models import WifiUser, WifiPlan
from app.services.mikrotik_service import MikroTikService
from datetime import datetime, timedelta
from flask import current_app
import logging

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self):
        self.mikrotik = MikroTikService()
    
    def create_user(self, username, password, phone_number, plan_id, email=None):
        """Create new WiFi user"""
        try:
            if WifiUser.query.filter_by(username=username).first():
                return {'success': False, 'message': 'Username already exists'}
            
            plan = WifiPlan.query.get(plan_id)
            if not plan:
                return {'success': False, 'message': 'Plan not found'}
            
            user = WifiUser(
                username=username,
                phone_number=phone_number,
                email=email,
                plan_id=plan_id,
                is_active=True,
                activation_date=datetime.utcnow(),
                expiry_date=datetime.utcnow() + timedelta(days=plan.duration_days)
            )
            user.set_password(password)
            
            if self.mikrotik.connect():
                if self.mikrotik.add_user(username, password, plan.bandwidth_limit):
                    db.session.add(user)
                    db.session.commit()
                    logger.info(f"Created user: {username}")
                    return {'success': True, 'message': 'User created successfully', 'user_id': user.id}
                else:
                    return {'success': False, 'message': 'Failed to add user to MikroTik'}
            else:
                return {'success': False, 'message': 'Failed to connect to MikroTik'}
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            db.session.rollback()
            return {'success': False, 'message': str(e)}
        finally:
            self.mikrotik.disconnect()
    
    def renew_user(self, user_id, plan_id):
        """Renew user subscription"""
        try:
            user = WifiUser.query.get(user_id)
            if not user:
                return {'success': False, 'message': 'User not found'}
            
            plan = WifiPlan.query.get(plan_id)
            if not plan:
                return {'success': False, 'message': 'Plan not found'}
            
            user.plan_id = plan_id
            user.expiry_date = datetime.utcnow() + timedelta(days=plan.duration_days)
            user.is_active = True
            user.data_used = 0
            
            if self.mikrotik.connect():
                self.mikrotik.enable_user(user.username)
                db.session.commit()
                logger.info(f"Renewed user: {user.username}")
                return {'success': True, 'message': 'User renewed successfully'}
            else:
                return {'success': False, 'message': 'Failed to connect to MikroTik'}
        except Exception as e:
            logger.error(f"Error renewing user: {str(e)}")
            db.session.rollback()
            return {'success': False, 'message': str(e)}
        finally:
            self.mikrotik.disconnect()
    
    def disable_user(self, user_id):
        """Disable user access"""
        try:
            user = WifiUser.query.get(user_id)
            if not user:
                return {'success': False, 'message': 'User not found'}
            
            user.is_active = False
            
            if self.mikrotik.connect():
                self.mikrotik.disable_user(user.username)
                db.session.commit()
                logger.info(f"Disabled user: {user.username}")
                return {'success': True, 'message': 'User disabled successfully'}
            else:
                return {'success': False, 'message': 'Failed to connect to MikroTik'}
        except Exception as e:
            logger.error(f"Error disabling user: {str(e)}")
            db.session.rollback()
            return {'success': False, 'message': str(e)}
        finally:
            self.mikrotik.disconnect()
    
    def get_user_stats(self, user_id):
        """Get user usage statistics"""
        try:
            user = WifiUser.query.get(user_id)
            if not user:
                return None
            
            if self.mikrotik.connect():
                traffic = self.mikrotik.get_user_traffic(user.username)
                if traffic:
                    user.data_used = (traffic['bytes_out'] + traffic['bytes_in']) / (1024 ** 3)
                    db.session.commit()
                
                return {
                    'username': user.username,
                    'plan': user.plan.name,
                    'status': 'active' if user.is_active and not user.is_expired() else 'inactive',
                    'expiry_date': user.expiry_date.isoformat() if user.expiry_date else None,
                    'data_used': user.data_used,
                    'traffic': traffic
                }
        except Exception as e:
            logger.error(f"Error getting user stats: {str(e)}")
            return None
        finally:
            self.mikrotik.disconnect()
