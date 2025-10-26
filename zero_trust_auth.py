import os
import jwt
import datetime
import logging
import hmac
from config import MFA_ENABLED

logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


class ZeroTrustAuth:
    def __init__(self, secret_key=None, test_mode=False):
        # Prefer environment variable for secrets; fallback to provided or config default is avoided here
        self.secret_key = secret_key or os.getenv('ZTA_SECRET_KEY')
        if not self.secret_key:
            logger.warning('ZTA secret key not found in environment; using insecure fallback (development only)')
            self.secret_key = 'naashonsecureiot_secret'
        self.mfa_enabled = MFA_ENABLED
        self.test_mode = test_mode

    def authenticate_device(self, device_id, password, mfa_code=None):
        """
        Authenticate device using ZTA principles. Returns token on success or error dict.
        In test_mode, passwords and MFA are simplified.
        """
        # Simulated password check (in production replace with hashed lookup)
        expected_password = os.getenv('DEVICE_PASSWORD', 'securepass') if self.test_mode else os.getenv('DEVICE_PASSWORD')
        if expected_password is None:
            # In non-test mode, require explicit configuration
            logger.error('DEVICE_PASSWORD not configured in environment')
            return {'error': 'Server misconfiguration'}

        if not hmac.compare_digest(password, expected_password):
            return {'error': 'Invalid credentials'}

        if self.mfa_enabled:
            # In test mode allow a default MFA code, otherwise expect env-provided code backend
            expected_mfa = os.getenv('MFA_CODE', '123456') if self.test_mode else os.getenv('MFA_CODE')
            if not mfa_code or not expected_mfa or not hmac.compare_digest(mfa_code, expected_mfa):
                return {'error': 'MFA required or invalid'}

        # Issue JWT token
        token = jwt.encode({
            'device_id': device_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }, self.secret_key, algorithm='HS256')

        logger.info(f"Device {device_id} authenticated")
        return {'token': token, 'message': 'Authenticated via ZTA'}

    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            return {'error': 'Token expired'}
        except jwt.InvalidTokenError:
            return {'error': 'Invalid token'}

    def refresh_token(self, token):
        """Attempt to refresh a token near expiry. Returns new token or error."""
        payload = self.verify_token(token)
        if isinstance(payload, dict) and payload.get('error'):
            return payload

        # Issue a new token with extended expiry
        new_token = jwt.encode({
            'device_id': payload.get('device_id'),
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }, self.secret_key, algorithm='HS256')
        logger.info(f"Refreshed token for device {payload.get('device_id')}")
        return {'token': new_token}

    def issue_token(self, device_id, ttl_hours=1, role='viewer'):
        """Issue a new token for a device with a role claim. Useful for admin provisioning."""
        token = jwt.encode({
            'device_id': device_id,
            'role': role,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=ttl_hours)
        }, self.secret_key, algorithm='HS256')
        logger.info(f"Issued token for device {device_id} with role {role}")
        return {'token': token}

    def continuous_verification(self, device_id, telemetry_data):
        """Continuous verification: simple heuristic (extendable).
        Deny if telemetry is clearly suspicious (e.g., very large packet sizes).
        """
        if telemetry_data.get('packet_size', 0) > 1000:
            logger.warning(f"Device {device_id} telemetry suspicious: {telemetry_data}")
            return False
        return True


if __name__ == "__main__":
    auth = ZeroTrustAuth(test_mode=True)
    response = auth.authenticate_device('dev1', 'securepass', '123456')
    print("Auth Response:", response)
    if 'token' in response:
        payload = auth.verify_token(response['token'])
        print("Token Payload:", payload)
