import sys
import os
import json
import tempfile
import importlib


def run_smoke_simulation():
    """Run a very short simulation (1 device, few packets) with MQTT mocked.

    This function is runnable as a script so the repository doesn't require pytest installed.
    """
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_path = os.path.abspath(tmp_dir.name)

    # Ensure project root is on sys.path so imports like `config` and other modules resolve
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    ledger_file = os.path.join(tmp_path, "ledger.json")
    model_dir = os.path.join(tmp_path, "models")
    os.makedirs(model_dir, exist_ok=True)

    # Patch config module before importing dependent modules
    cfg = importlib.import_module('config')
    cfg.LEDGER_FILE = ledger_file
    cfg.SIM_DEVICES = 1
    cfg.SIM_DURATION = 2
    cfg.MQTT_BROKER = 'localhost'
    cfg.MQTT_PORT = 1884
    cfg.ML_MODEL_PATH = os.path.join(model_dir, 'anomaly_model.pkl')

    # Create dummy paho.mqtt.client.Client class and register paho package modules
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

    # Insert fake package modules into sys.modules for paho.mqtt.client import path
    import types
    paho_pkg = types.ModuleType('paho')
    mqtt_pkg = types.ModuleType('paho.mqtt')
    client_mod = types.ModuleType('paho.mqtt.client')
    client_mod.Client = DummyClient
    mqtt_pkg.client = client_mod
    paho_pkg.mqtt = mqtt_pkg
    sys.modules['paho'] = paho_pkg
    sys.modules['paho.mqtt'] = mqtt_pkg
    sys.modules['paho.mqtt.client'] = client_mod

    # Now import and run the simulation
    from simulation import IoTSimulator

    sim = IoTSimulator()
    sim.run_simulation()

    # Assertions
    assert os.path.exists(ledger_file), "ledger.json was not created"
    with open(ledger_file, 'r') as f:
        ledger = json.load(f)
    assert isinstance(ledger, list) and len(ledger) > 0

    from blockchain_logger import BlockchainLogger
    logger = BlockchainLogger()
    assert logger.verify_integrity() is True


if __name__ == '__main__':
    run_smoke_simulation()
