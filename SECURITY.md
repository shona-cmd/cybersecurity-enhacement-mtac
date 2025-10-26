# Security notes

This repository is an experimental simulation for IoT security. Treat the following as guidance for development and not production-ready defaults.

- Do not commit private keys, certificates, or model artifacts. `models/`, `ledger.json`, and `certs/` are in `.gitignore`.
- Move secrets out of `config.py` into environment variables before production. Example env var names: `ZTA_SECRET_KEY`, `MQTT_TLS_CERT`, `MQTT_TLS_KEY`.
- Limit access to any production ledger storage and rotate keys regularly.
- If you expose the dashboard, enable TLS and enforce strong authentication and role-based access.

Responsible disclosure: contact the repo owner for any security findings.

## Mutual TLS (mTLS) development guide

To require client certificates in development, generate a CA and server/client certificates (see `README.md`).
Set `MTLS_ENABLED = True` in `config.py` and place certs in `certs/` as configured by `MTLS_CERTFILE`, `MTLS_KEYFILE`, and `MTLS_CAFILE`.

Production note: use a proper TLS terminator and a managed PKI for client cert issuance and revocation.
