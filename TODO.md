# NaashonSecureIoT Framework — Prioritized Action Plan

This file lists short-term and medium-term tasks to make the repository reproducible, testable, and safer for experimentation.

Short notes about current repo state (quick scan):
- Core modules exist: `anomaly_detection.py`, `blockchain_logger.py`, `zero_trust_auth.py`, `simulation.py`, `asset_inventory.py`, `dashboard.py` (present but may need wiring).
- Model file placeholder at `models/anomaly_model.pkl` and ledger at `ledger.json`.
- `requirements.txt` has reasonable packages but lacks explicit pins for all transitive deps.

Priority tasks (order matters):

1) Make the project runnable locally (estimate: 1-2 hours)
	- Create a virtualenv and pin dependencies (update `requirements.txt` if needed).
	- Provide a minimal `README.md` with setup and run instructions.
	- Verification: `python simulation.py` runs a short smoke simulation (SIM_DEVICES=2, SIM_DURATION small) and writes `ledger.json`.

2) Fix/verify anomaly detection scoring logic (estimate: 30-60 mins)
	- Issue: `ANOMALY_THRESHOLD` is treated as an absolute threshold on IsolationForest's negative score — adjust to use model-specific scoring or percentile.
	- Add input validation and safe model load (fail gracefully if `models/anomaly_model.pkl` missing).
	- Verification: unit test for `detect_anomaly` with normal and anomalous samples.

3) Harden file IO and logging (estimate: 1 hour)
	- Replace prints with structured `logging` (rotate logs optionally).
	- Add atomic writes for `ledger.json` (write temp then rename) and handle concurrent access.
	- Verification: logs appear and `ledger.json` survives repeated appends; integrity check passes.

4) Improve Zero Trust auth placeholders (estimate: 1 hour)
	- Replace hard-coded secrets and MFA codes with configurable backends (or configurable test-mode only values).
	- Add token expiry checks and refresh flow in `ZeroTrustAuth`.
	- Verification: simulated device auth flow documented and tested.

5) Add small smoke tests and CI (estimate: 2-4 hours)
	- Add `tests/test_smoke.py` that runs a short simulation, asserts ledger appended and `BlockchainLogger.verify_integrity()` True.
	- Add GitHub Actions workflow for lint + run smoke test on push.

6) Document security posture and data handling (estimate: 1 hour)
	- Document which files are sensitive (`models/anomaly_model.pkl`, `ledger.json`, `config.py` secrets).
	- Add `.gitignore` entries for model/ledger/certs/keys and advise storing secrets in env vars.

Medium-term (non-blocking) improvements:
- Move anomaly model to a proper training script and store model metadata (version, training date).
- Add role-based access control to `dashboard.py` and enable TLS for MQTT simulation.
- Replace simple blockchain simulation with a consensus stub or append-only log library if stronger guarantees needed.

Quick actionable checklist (next steps you can take now):
- [ ] Update `requirements.txt` to pin all versions and include `joblib` and `pytest`.
- [ ] Add `README.md` with virtualenv setup and run instructions.
- [ ] Modify `anomaly_detection.py` to use a safer threshold check and add try/except for model load.
- [ ] Add basic logging to `simulation.py`, `blockchain_logger.py`, `anomaly_detection.py`.
- [ ] Add `.gitignore` (ignore `models/`, `ledger.json`, `certs/`).

Owners and estimates (suggested):
- Repo owner: you — sprint tasks 1–3 (3–4 hours)
- Tests/CI: another contributor or you (2–3 hours)
- Docs & security: 1 hour

Verification checklist (how to confirm each step):
- Run smoke sim: `python simulation.py` (with `SIM_DEVICES=2` in `config.py` for speed) and check `ledger.json` updated.
- Run tests: `pytest -q` and confirm smoke test passes.
- Inspect logs: `logs/simulation.log` (or stdout) for structured messages.

Notes and assumptions
- Assumed local MQTT broker is available; if not, the simulation uses `paho-mqtt` to connect — consider mocking MQTT in tests.
- Assumed `models/anomaly_model.pkl` can be generated at first run; training script is lightweight (current default trains IsolationForest on example rows).

If you want, I can implement the following now:
- Add a minimal `README.md` and `.gitignore`.
- Add safe model load and logging to `anomaly_detection.py` and `blockchain_logger.py`.
- Add `pytest` smoke test for simulation.

Mark which of these you'd like me to start with. If you don't specify, I'll create `README.md`, `.gitignore`, and implement safe model loading + basic logging as the next change.
