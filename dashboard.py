from flask import Flask, render_template_string, request, jsonify, abort
import time
import pandas as pd
from asset_inventory import df as assets_df  # Import from asset_inventory.py
from anomaly_detection import AnomalyDetector
from blockchain_logger import BlockchainLogger
from zero_trust_auth import ZeroTrustAuth
import config
try:
    if config.CORS_ENABLED:
        from flask_cors import CORS
except Exception:
    CORS = None

app = Flask(__name__)

# Enforce a simple maximum content length for API requests
app.config['MAX_CONTENT_LENGTH'] = config.API_MAX_CONTENT_LENGTH

# Simple in-memory rate limiter: {key: [timestamps]}
_rate_store = {}


def _client_key():
    # Use remote_addr as client key; in prod behind proxies use X-Forwarded-For carefully
    return request.remote_addr or 'unknown'


def _check_rate_limit():
    key = _client_key()
    now = time.time()
    window = 60
    allowed = config.API_RATE_LIMIT_PER_MIN
    rec = _rate_store.get(key, [])
    # drop timestamps older than window
    rec = [t for t in rec if now - t < window]
    if len(rec) >= allowed:
        return False
    rec.append(now)
    _rate_store[key] = rec
    return True

# Enable CORS in development if configured
if config.CORS_ENABLED and 'CORS' in globals() and CORS:
    CORS(app)

# Initialize components
detector = AnomalyDetector()
logger = BlockchainLogger()
auth = ZeroTrustAuth()


def require_token(role=None):
    """Decorator-like helper to verify JWT token from Authorization header and optional role."""
    def _check():
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            abort(401, 'Authorization header required')
        token = auth_header.split(' ', 1)[1]
        payload = auth.verify_token(token)
        if isinstance(payload, dict) and payload.get('error'):
            abort(401, payload.get('error'))
        user_role = payload.get('role', 'viewer')
        if role and user_role != role:
            abort(403, 'Insufficient role')
        return payload
    return _check

# HTML Template for Dashboard
DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>NaashonSecureIoT Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 8px; padding: 0; }
        table { width: 100%; border-collapse: collapse; font-size: 14px; }
        th, td { padding: 6px; text-align: left; border: 1px solid #ddd; }
        h1, h2 { margin: 8px 0; }
        form { margin: 8px 0; }
        input[type="number"], input[type="text"], select { width: 100%; padding: 6px; margin: 4px 0; box-sizing: border-box; }
        input[type="submit"] { padding: 8px 12px; }
        pre { white-space: pre-wrap; word-wrap: break-word; max-height: 200px; overflow: auto; }
        @media(min-width:800px){ table{font-size:13px;} }
    </style>
</head>
<body>
    <h1>NaashonSecureIoT Dashboard</h1>
    <h2>Asset Inventory</h2>
    <table border="1">
        <tr>
            <th>Asset Name</th>
            <th>Type</th>
            <th>Owner</th>
            <th>Sensitive Data?</th>
            <th>MFA Enabled?</th>
            <th>Risk if Lost</th>
        </tr>
        {% for _, row in assets.iterrows() %}
        <tr>
            <td>{{ row['Asset Name'] }}</td>
            <td>{{ row['Type'] }}</td>
            <td>{{ row['Owner'] }}</td>
            <td>{{ row['Sensitive Data?'] }}</td>
            <td>{{ row['MFA Enabled?'] }}</td>
            <td>{{ row['Risk if Lost'] }}</td>
        </tr>
        {% endfor %}
    </table>
    <h2>High-Risk Assets</h2>
    <table border="1">
        <tr>
            <th>Asset Name</th>
            <th>Sensitive Data?</th>
            <th>MFA Enabled?</th>
            <th>Risk if Lost</th>
        </tr>
        {% for _, row in high_risk.iterrows() %}
        <tr>
            <td>{{ row['Asset Name'] }}</td>
            <td>{{ row['Sensitive Data?'] }}</td>
            <td>{{ row['MFA Enabled?'] }}</td>
            <td>{{ row['Risk if Lost'] }}</td>
        </tr>
        {% endfor %}
    </table>
    <h2>Blockchain Logs</h2>
    <pre>{{ logs }}</pre>
    <h2>Test Anomaly Detection</h2>
    <form action="/detect" method="post">
        Packet Size: <input type="number" name="packet_size"><br>
        Latency: <input type="number" name="latency"><br>
        CPU Usage: <input type="number" name="cpu_usage"><br>
        <input type="submit" value="Detect">
    </form>
    <p>{{ anomaly_result }}</p>
    <h2>Admin - Register Device</h2>
    <form action="/admin/register" method="post" id="admin-register-form">
        Device ID: <input type="text" name="device_id"><br>
        Role: <select name="role"><option>viewer</option><option>admin</option><option>operator</option></select><br>
        <input type="submit" value="Register">
    </form>
    <div id="admin-result">{% if admin_result %}
        <strong>Issued Token:</strong>
        <pre>{{ admin_result }}</pre>
    {% endif %}</div>
</body>
</html>
"""

@app.route('/')
def dashboard():
    # Load assets from asset_inventory.py
    payload = require_token()()
    high_risk = assets_df[(assets_df['Sensitive Data?'] != 'No') & (assets_df['MFA Enabled?'].isin(['No', 'Partial']))]
    logs = logger.get_logs()
    return render_template_string(DASHBOARD_HTML, assets=assets_df, high_risk=high_risk, logs=logs, anomaly_result="", admin_result='')

@app.route('/detect', methods=['POST'])
def detect_anomaly():
    data = {
        'packet_size': int(request.form['packet_size']),
        'latency': int(request.form['latency']),
        'cpu_usage': int(request.form['cpu_usage'])
    }
    payload = require_token()()
    anomaly, score = detector.detect_anomaly(data)
    result = f"Anomaly: {anomaly}, Score: {score}"
    if anomaly:
        logger.create_block({'device_id': 'test_dev', 'event': 'anomaly_detected', 'details': data})
    high_risk = assets_df[(assets_df['Sensitive Data?'] != 'No') & (assets_df['MFA Enabled?'].isin(['No', 'Partial']))]
    logs = logger.get_logs()
    return render_template_string(DASHBOARD_HTML, assets=assets_df, high_risk=high_risk, logs=logs, anomaly_result=result, admin_result='')


@app.route('/admin/register', methods=['POST'])
def admin_register():
    # Admin-only endpoint to issue device tokens
    payload = require_token(role='admin')()
    # Accept form or JSON
    if request.form:
        device_id = request.form.get('device_id')
        role = request.form.get('role', 'viewer')
    else:
        data = request.get_json() or {}
        device_id = data.get('device_id')
        role = data.get('role', 'viewer')
    if not device_id:
        return jsonify({'error': 'device_id required'}), 400
    token_resp = auth.issue_token(device_id, ttl_hours=24, role=role)
    # If called from dashboard form, re-render dashboard with token displayed
    if request.form:
        high_risk = assets_df[(assets_df['Sensitive Data?'] != 'No') & (assets_df['MFA Enabled?'].isin(['No', 'Partial']))]
        logs = logger.get_logs()
        return render_template_string(DASHBOARD_HTML, assets=assets_df, high_risk=high_risk, logs=logs, anomaly_result='', admin_result=token_resp)
    return jsonify(token_resp)


@app.route('/api/detect', methods=['POST'])
def api_detect():
    """API endpoint: POST JSON telemetry -> returns anomaly boolean and score."""
    payload = require_token()()
    data = request.get_json() or {}
    try:
        telemetry = {
            'packet_size': int(data.get('packet_size', 0)),
            'latency': int(data.get('latency', 0)),
            'cpu_usage': int(data.get('cpu_usage', 0)),
        }
    except (TypeError, ValueError):
        return jsonify({'error': 'invalid telemetry values'}), 400

    if not _check_rate_limit():
        return jsonify({'error': 'rate limit exceeded'}), 429

    anomaly, score = detector.detect_anomaly(telemetry)
    # Log if anomaly
    device_id = payload.get('device_id') or data.get('device_id') or 'unknown'
    if anomaly:
        logger.create_block({'device_id': device_id, 'event': 'anomaly_detected', 'details': telemetry})
    return jsonify({'anomaly': bool(anomaly), 'score': float(score)})


@app.route('/api/logs', methods=['GET'])
def api_logs():
    """API endpoint: GET logs; operator or admin only."""
    payload = require_token()()
    role = payload.get('role', 'viewer')
    if role not in ('operator', 'admin'):
        abort(403, 'operator role required')
    if not _check_rate_limit():
        return jsonify({'error': 'rate limit exceeded'}), 429
    device_id = request.args.get('device_id')
    logs = logger.get_logs(device_id)
    return jsonify({'logs': logs})


@app.route('/api/register', methods=['POST'])
def api_register():
    """Admin-only JSON endpoint to issue device tokens."""
    payload = require_token(role='admin')()
    data = request.get_json() or {}
    device_id = data.get('device_id')
    role = data.get('role', 'viewer')
    if not _check_rate_limit():
        return jsonify({'error': 'rate limit exceeded'}), 429
    if not device_id:
        return jsonify({'error': 'device_id required'}), 400
    token_resp = auth.issue_token(device_id, ttl_hours=24, role=role)
    return jsonify(token_resp)


def _extract_cn_from_subject(subject):
    """Extract CN from a certificate subject string like '/CN=mobile-client' or 'CN=mobile-client,..'."""
    if not subject:
        return None
    # common patterns
    try:
        # /CN=foo or CN=foo
        import re
        m = re.search(r"/?CN=([^/,+]+)", subject)
        if m:
            return m.group(1)
    except Exception:
        return None
    return None


@app.route('/mtls/token', methods=['GET'])
def mtls_token():
    """Issue a token for a client authenticated by mTLS. This endpoint requires mTLS at transport layer.

    It extracts the client certificate subject CN from common headers set by a TLS terminator
    (e.g., `X-SSL-CLIENT-S-DN` or `SSL_CLIENT_CERT`) or from WSGI environ and issues a JWT for that CN.
    """
    if not getattr(config, 'MTLS_ENABLED', False):
        return jsonify({'error': 'mTLS not enabled on server'}), 400

    # Try common headers set by proxies/terminators
    subj = request.headers.get('X-SSL-CLIENT-S-DN') or request.headers.get('X-SSL-CLIENT-SUBJECT')
    if not subj:
        # WSGI environ may provide raw cert or subject
        subj = request.environ.get('SSL_CLIENT_CERT') or request.environ.get('SSL_CLIENT_S_DN') or request.environ.get('HTTP_SSL_CLIENT_S_DN')

    cn = _extract_cn_from_subject(subj)
    if not cn:
        return jsonify({'error': 'client certificate CN not found; ensure TLS terminator forwards subject'}), 400

    # Map CN to a device id and issue token (role can be configured; default operator)
    device_id = cn
    token_resp = auth.issue_token(device_id, ttl_hours=24, role='operator')
    return jsonify(token_resp)

if __name__ == '__main__':
    if getattr(config, 'MTLS_ENABLED', False):
        import ssl
        context = ssl.create_default_context(purpose=ssl.Purpose.CLIENT_AUTH)
        context.verify_mode = ssl.CERT_REQUIRED
        context.load_cert_chain(certfile=config.MTLS_CERTFILE, keyfile=config.MTLS_KEYFILE)
        context.load_verify_locations(cafile=config.MTLS_CAFILE)
        # Note: Flask's builtin server supports SSLContext in run()
        app.run(host=config.DASHBOARD_HOST, port=config.DASHBOARD_PORT, debug=True, ssl_context=context)
    else:
        app.run(host=config.DASHBOARD_HOST, port=config.DASHBOARD_PORT, debug=True)
