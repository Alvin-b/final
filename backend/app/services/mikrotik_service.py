import routeros
from flask import current_app
import logging

logger = logging.getLogger(__name__)

class MikroTikService:
    def __init__(self, station=None):
        """Initialize MikroTik service with optional station config"""
        self.conn = None
        self.station = station

    def _get_station_config(self):
        """Get station config from parameter or database"""
        if self.station:
            return self.station
        
        # Fallback to database - get default station
        from app.models import MikroTikStation
        station = MikroTikStation.query.filter_by(is_default=True, is_active=True).first()
        
        if not station:
            raise ValueError("No default MikroTik station configured")
        
        self.station = station
        return station

    def connect(self):
        """Establish connection to MikroTik"""
        try:
            station = self._get_station_config()
            
            self.conn = routeros.RouterOS(
                host=station.ip_address,
                username=station.username,
                password=station.password,
                port=station.port
            )
            logger.info(f"Connected to MikroTik station: {station.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to MikroTik: {str(e)}")
            return False

    def disconnect(self):
        """Close MikroTik connection"""
        if self.conn:
            try:
                self.conn.close()
            except:
                pass

    def test_connection(self):
        """Test connection to MikroTik"""
        try:
            if not self.conn:
                self.connect()
            
            # Test by getting identity
            result = self.conn.talk('/system/identity/print')
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {str(e)}")
            return False

    def get_version(self):
        """Get MikroTik version"""
        try:
            if not self.conn:
                self.connect()
            
            result = self.conn.talk('/system/package/print')
            if result:
                for item in result:
                    if item.get('name') == 'system':
                        return item.get('version')
            return None
        except Exception as e:
            logger.error(f"Failed to get version: {str(e)}")
            return None

    def add_user(self, username, password, bandwidth_limit=None):
        """Add PPP user to MikroTik"""
        try:
            if not self.conn:
                self.connect()

            params = {
                'name': username,
                'password': password,
                'service': 'pppoe,hotspot',
                'disabled': 'no'
            }

            if bandwidth_limit:
                params['rate-limit'] = f"{bandwidth_limit}M/0"

            self.conn.talk('/ppp/secret/add', **params)
            logger.info(f"Added PPP user: {username}")
            return True
        except Exception as e:
            logger.error(f"Failed to add user to MikroTik: {str(e)}")
            return False

    def disable_user(self, username):
        """Disable user in MikroTik"""
        try:
            if not self.conn:
                self.connect()

            query = {'name': username}
            result = self.conn.talk('/ppp/secret/print', **query)

            if result:
                user_id = result[0]['.id']
                self.conn.talk('/ppp/secret/set', **{'.id': user_id, 'disabled': 'yes'})
                logger.info(f"Disabled user: {username}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to disable user: {str(e)}")
            return False

    def enable_user(self, username):
        """Enable user in MikroTik"""
        try:
            if not self.conn:
                self.connect()

            query = {'name': username}
            result = self.conn.talk('/ppp/secret/print', **query)

            if result:
                user_id = result[0]['.id']
                self.conn.talk('/ppp/secret/set', **{'.id': user_id, 'disabled': 'no'})
                logger.info(f"Enabled user: {username}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to enable user: {str(e)}")
            return False

    def delete_user(self, username):
        """Remove user from MikroTik"""
        try:
            if not self.conn:
                self.connect()

            query = {'name': username}
            result = self.conn.talk('/ppp/secret/print', **query)

            if result:
                user_id = result[0]['.id']
                self.conn.talk('/ppp/secret/remove', **{'.id': user_id})
                logger.info(f"Deleted user: {username}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete user: {str(e)}")
            return False

    def get_active_sessions(self):
        """Get all active PPP sessions"""
        try:
            if not self.conn:
                self.connect()

            result = self.conn.talk('/ppp/active/print')
            return result
        except Exception as e:
            logger.error(f"Failed to get active sessions: {str(e)}")
            return []

    def get_user_traffic(self, username):
        """Get user traffic information"""
        try:
            if not self.conn:
                self.connect()

            query = {'name': username}
            result = self.conn.talk('/ppp/active/print', **query)

            if result:
                return {
                    'bytes_in': result[0].get('bytes-in', 0),
                    'bytes_out': result[0].get('bytes-out', 0),
                    'packets_in': result[0].get('packets-in', 0),
                    'packets_out': result[0].get('packets-out', 0)
                }
            return None
        except Exception as e:
            logger.error(f"Failed to get user traffic: {str(e)}")
            return None

    def add_hotspot_user(self, username, password, comment=None):
        """Add hotspot user to MikroTik"""
        try:
            if not self.conn:
                self.connect()

            params = {
                'name': username,
                'password': password
            }

            if comment:
                params['comment'] = comment

            self.conn.talk('/ip/hotspot/user/add', **params)
            logger.info(f"Added hotspot user: {username}")
            return True
        except Exception as e:
            logger.error(f"Failed to add hotspot user: {str(e)}")
            return False

    def remove_hotspot_user(self, username):
        """Remove hotspot user from MikroTik"""
        try:
            if not self.conn:
                self.connect()

            query = {'name': username}
            result = self.conn.talk('/ip/hotspot/user/print', **query)

            if result:
                user_id = result[0]['.id']
                self.conn.talk('/ip/hotspot/user/remove', **{'.id': user_id})
                logger.info(f"Removed hotspot user: {username}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to remove hotspot user: {str(e)}")
            return False

    def disable_hotspot_user(self, username):
        """Disable hotspot user"""
        try:
            if not self.conn:
                self.connect()

            query = {'name': username}
            result = self.conn.talk('/ip/hotspot/user/print', **query)

            if result:
                user_id = result[0]['.id']
                self.conn.talk('/ip/hotspot/user/set', **{'.id': user_id, 'disabled': 'yes'})
                logger.info(f"Disabled hotspot user: {username}")
                return True
            return False
        except Exc
