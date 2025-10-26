# Configuration for NaashonSecureIoT Framework

# ML Anomaly Detection
ANOMALY_THRESHOLD = 0.95  # Detection accuracy target
ML_MODEL_PATH = 'models/anomaly_model.pkl'  # Placeholder for trained model

# Blockchain Simulation
BLOCKCHAIN_NODES = 3  # Simulated nodes
LEDGER_FILE = 'ledger.json'  # Tamper-proof log storage
LEDGER_BACKEND = 'json'  # 'json' or 'sqlite'
LEDGER_DB = 'ledger.db'  # used when LEDGER_BACKEND == 'sqlite'

# Zero Trust Architecture
ZTA_SECRET_KEY = 'naashonsecureiot_secret'  # For JWT tokens
MFA_ENABLED = True

# Network Simulation
MQTT_BROKER = 'localhost'
MQTT_PORT = 1884
TLS_CERT = 'certs/server.crt'  # Placeholder for TLS cert
MQTT_TLS_ENABLED = False
MQTT_TLS_KEY = 'certs/server.key'
MQTT_TLS_CA = 'certs/ca.crt'

# Dashboard
DASHBOARD_HOST = '0.0.0.0'
DASHBOARD_PORT = 5000
CORS_ENABLED = False  # Enable for local mobile/browser access (development only)
# API hardening defaults
API_RATE_LIMIT_PER_MIN = 60  # requests per minute per client (in-memory limiter)
API_MAX_CONTENT_LENGTH = 16 * 1024  # 16 KiB

# Mutual TLS (development support)
MTLS_ENABLED = False
MTLS_CERTFILE = 'certs/server.crt'
MTLS_KEYFILE = 'certs/server.key'
MTLS_CAFILE = 'certs/ca.crt'  # CA used to verify client certs

# Simulation
SIM_DEVICES = 100  # Number of simulated IoT devices
SIM_DURATION = 60  # Simulation time in seconds

# Hardware Specs (for reference)
EDGE_NODE_SPEC = {'cpu': 'Raspberry Pi 4', 'ram': '4GB', 'storage': '32GB'}
CLOUD_SPEC = {'cpu': '4 vCPUs', 'ram': '16GB', 'storage': '100GB'}
