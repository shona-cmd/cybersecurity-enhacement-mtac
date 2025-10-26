"""Simple API tests using Flask test client.

These are lightweight and run without network.
"""
import json
from dashboard import app
from zero_trust_auth import ZeroTrustAuth


def test_api_endpoints():
    auth = ZeroTrustAuth(test_mode=True)
    admin_token = auth.issue_token('admin1', ttl_hours=1, role='admin')['token']

    client = app.test_client()

    # Register a device via API
    headers = {'Authorization': f'Bearer {admin_token}'}
    resp = client.post('/api/register', json={'device_id': 'mobile_dev', 'role': 'operator'}, headers=headers)
    assert resp.status_code == 200
    body = resp.get_json()
    assert 'token' in body

    # Use the issued token to POST telemetry
    device_token = body['token']
    headers_device = {'Authorization': f'Bearer {device_token}'}
    resp2 = client.post('/api/detect', json={'packet_size': 200, 'latency': 50, 'cpu_usage': 40, 'device_id': 'mobile_dev'}, headers=headers_device)
    assert resp2.status_code == 200
    body2 = resp2.get_json()
    assert 'anomaly' in body2 and 'score' in body2

    # Operator can fetch logs
    resp3 = client.get('/api/logs', headers=headers_device)
    assert resp3.status_code == 200
    body3 = resp3.get_json()
    assert 'logs' in body3


if __name__ == '__main__':
    test_api_endpoints()
    print('API tests passed')
