"""Standalone tests for ZeroTrustAuth (runnable as script).

Tests:
- authenticate_device with correct creds
- verify_token returns payload
- refresh_token issues new token
- expired token handling (simulate by issuing a short-lived token)
"""
import os
import time
import importlib

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in __import__('sys').path:
    __import__('sys').path.insert(0, project_root)

from zero_trust_auth import ZeroTrustAuth


def run_tests():
    os.environ['ZTA_SECRET_KEY'] = 'testsecret'
    os.environ['DEVICE_PASSWORD'] = 'securepass'
    os.environ['MFA_CODE'] = '123456'

    auth = ZeroTrustAuth(test_mode=True)

    resp = auth.authenticate_device('devX', 'securepass', '123456')
    assert 'token' in resp, f"Auth failed: {resp}"
    token = resp['token']

    payload = auth.verify_token(token)
    assert payload.get('device_id') == 'devX'

    # Refresh token
    new = auth.refresh_token(token)
    assert 'token' in new

    # Issue a short-lived token to test expiry
    short_token = __import__('jwt').encode({'device_id': 'devX', 'exp': time.time() - 10}, os.environ['ZTA_SECRET_KEY'], algorithm='HS256')
    expired = auth.verify_token(short_token)
    assert isinstance(expired, dict) and expired.get('error') == 'Token expired'

    print('ZeroTrust tests passed')


if __name__ == '__main__':
    run_tests()
