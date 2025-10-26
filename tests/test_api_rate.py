"""Tests for API rate limiting and payload size enforcement."""
import time
from dashboard import app
from zero_trust_auth import ZeroTrustAuth
import config


def test_rate_limit():
    # Temporarily lower rate limit for test
    old_limit = config.API_RATE_LIMIT_PER_MIN
    config.API_RATE_LIMIT_PER_MIN = 3

    auth = ZeroTrustAuth(test_mode=True)
    admin_token = auth.issue_token('admin1', ttl_hours=1, role='admin')['token']
    client = app.test_client()

    # register device first
    headers = {'Authorization': f'Bearer {admin_token}'}
    resp = client.post('/api/register', json={'device_id': 'rdev', 'role': 'operator'}, headers=headers)
    assert resp.status_code == 200
    token = resp.get_json()['token']

    headers_device = {'Authorization': f'Bearer {token}'}

    # Send allowed number
    for i in range(3):
        r = client.post('/api/detect', json={'packet_size': 100, 'latency': 10, 'cpu_usage': 10, 'device_id': 'rdev'}, headers=headers_device)
        assert r.status_code == 200

    # Next should be rate limited
    r2 = client.post('/api/detect', json={'packet_size': 100, 'latency': 10, 'cpu_usage': 10, 'device_id': 'rdev'}, headers=headers_device)
    assert r2.status_code == 429

    # restore
    config.API_RATE_LIMIT_PER_MIN = old_limit


if __name__ == '__main__':
    test_rate_limit()
    print('Rate limit test passed')
