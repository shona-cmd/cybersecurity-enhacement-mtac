# NaashonSecureIoT (MTAC)

Minimal README for running the repository locally for testing and development.

Quick start

1. Create a virtual environment and install deps:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Run a short simulation (recommended for first run):

- Edit `config.py` and set `SIM_DEVICES = 2` and `SIM_DURATION = 30` for a fast smoke run.
- Run:

```bash
python simulation.py
```

What this does
- Trains or loads a simple IsolationForest anomaly model (saved to `models/anomaly_model.pkl`).
- Runs simulated devices that publish telemetry via MQTT (local broker expected at `MQTT_BROKER` in config).
- Logs events to `ledger.json` via a simple append-only simulated blockchain logger.

Notes and safety
- Sensitive/artifact files are ignored via `.gitignore`: `models/`, `ledger.json`, and `certs/`.
- Do not commit secrets; move `ZTA_SECRET_KEY` to an environment variable for production.

MQTT TLS (optional)
- To enable TLS for MQTT simulation set `MQTT_TLS_ENABLED=True` in `config.py` or use environment variables and provide `MQTT_TLS_CERT`, `MQTT_TLS_KEY`, and `MQTT_TLS_CA`.
- For local testing you can keep TLS disabled (default).

Secrets and environment variables
- Use `.env` or environment variables for secrets in development. See `.env.example` for names.
- See `SECURITY.md` for a short security checklist.

Next recommended steps
- Run smoke tests (to be added) with `pytest`.
- Improve logging and add CI for automated smoke runs.

Mobile Access (phone on same network)
------------------------------------

For quick local testing from a phone or tablet on your LAN:

1. Ensure the machine running the dashboard is on the same Wi-Fi/network as your phone.
2. Start the Flask dashboard bound to all interfaces (already default in `config.py`):

```bash
# from project root
export FLASK_ENV=development
python dashboard.py
# or run via gunicorn for slightly better handling on dev machines
# gunicorn -b 0.0.0.0:5000 dashboard:app
```

3. Find the host machine IP (e.g., `192.168.1.10`) and open on your phone:

	http://<host-ip>:5000/

4. If you want the browser on the phone to call the API directly, enable development CORS (in `config.py` set `CORS_ENABLED = True`) and install `Flask-Cors`.

Security notes:
- Only enable `CORS_ENABLED` in trusted development environments; do not enable it on production servers.
- Do not expose this development server to the public internet. Use a properly configured reverse proxy with TLS and authentication for production.
- Use HTTPS and rotate `ZTA_SECRET_KEY` in production. Keep tokens and secrets out of logs and repo.

API usage from mobile apps
--------------------------

Use the JSON endpoints with a Bearer token issued by an admin. Example headers:

```
Authorization: Bearer <token>
Content-Type: application/json
```

Endpoints:
- POST /api/register (admin role) -> {device_id, role} => {token}
- POST /api/detect -> {packet_size, latency, cpu_usage, device_id?} => {anomaly, score}
- GET /api/logs?device_id=<id> (operator/admin role) => {logs}

Mutual TLS (mTLS) for mobile client auth (development)
----------------------------------------------------

You can enable mutual TLS to require client certificates when connecting to the dashboard/API (development-only).

1. Generate a CA and server/client certificates (example using openssl):

```bash
# create CA
openssl genrsa -out ca.key 2048
openssl req -x509 -new -nodes -key ca.key -subj "/CN=nsio-ca" -days 3650 -out ca.crt

# server cert
openssl genrsa -out server.key 2048
openssl req -new -key server.key -subj "/CN=server" -out server.csr
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365

# client cert
openssl genrsa -out client.key 2048
openssl req -new -key client.key -subj "/CN=mobile-client" -out client.csr
openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out client.crt -days 365
```

2. Place `server.crt`, `server.key`, and `ca.crt` in `certs/` and set `config.MTLS_ENABLED = True` (development only).

3. Run the dashboard; clients must present the `client.crt` and `client.key` when connecting. Example with `curl`:

```bash
curl --key client.key --cert client.crt --cacert ca.crt https://<host-ip>:5000/
```

Security note: mTLS is strong for client auth, but for production use a proper reverse proxy (nginx, envoy) or TLS-terminating load balancer and manage keys/certs via a secure CA/PKI.

Token issuance for mTLS clients
--------------------------------

If your TLS terminator forwards the client certificate subject in headers (for example `X-SSL-CLIENT-S-DN`), the server exposes a convenience endpoint:

```
GET /mtls/token
```

This endpoint extracts the CN from the client certificate subject and returns a JWT for that identity (role=operator by default). Ensure the TLS terminator forwards the subject safely and only from trusted components.

# cybersecurity-enhacement-mtac
