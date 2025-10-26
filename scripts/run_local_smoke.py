"""Run a quick local smoke simulation without external MQTT by mocking paho.

This script adjusts `config` for a short run and executes `simulation.IoTSimulator`.
"""
import sys
import os
import types
import tempfile
import importlib

# Ensure project root on path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Setup temp ledger location
tmpdir = tempfile.mkdtemp(prefix='nsio_smoke_')
ledger_path = os.path.join(tmpdir, 'ledger.json')

# Patch config
cfg = importlib.import_module('config')
cfg.LEDGER_FILE = ledger_path
cfg.SIM_DEVICES = 2
cfg.SIM_DURATION = 10

# Ensure test-mode auth values are present for local smoke runs and match the simulator defaults
# (simulation.py uses 'securepass' and '123456' for local simulations)
os.environ.setdefault('DEVICE_PASSWORD', 'securepass')
os.environ.setdefault('MFA_CODE', '123456')

# Fake paho mqtt client
class DummyClient:
    def __init__(self, *args, **kwargs):
        pass

    def connect(self, host, port, keepalive):
        return 0

    def loop_start(self):
        return None

    def loop_stop(self):
        return None

    def publish(self, topic, payload):
        return None

fake_paho = types.ModuleType('paho')
fake_mqtt = types.ModuleType('paho.mqtt')
fake_client = types.ModuleType('paho.mqtt.client')
fake_client.Client = DummyClient
fake_mqtt.client = fake_client
fake_paho.mqtt = fake_mqtt
sys.modules['paho'] = fake_paho
sys.modules['paho.mqtt'] = fake_mqtt
sys.modules['paho.mqtt.client'] = fake_client

from simulation import IoTSimulator

def main():
    sim = IoTSimulator()
    sim.run_simulation()
    print(f"Smoke run ledger: {ledger_path}")

if __name__ == '__main__':
    main()
