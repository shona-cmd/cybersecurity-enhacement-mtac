import time
import random
import paho.mqtt.client as mqtt
from anomaly_detection import AnomalyDetector
from blockchain_logger import BlockchainLogger
from zero_trust_auth import ZeroTrustAuth
from config import SIM_DEVICES, SIM_DURATION, MQTT_BROKER, MQTT_PORT
from config import MQTT_TLS_ENABLED, TLS_CERT, MQTT_TLS_KEY, MQTT_TLS_CA

class IoTSimulator:
    def __init__(self):
        self.devices = [f'dev{i}' for i in range(SIM_DEVICES)]
        self.detector = AnomalyDetector()
        self.logger = BlockchainLogger()
        self.auth = ZeroTrustAuth()
        self.client = mqtt.Client()
        # Configure TLS if enabled
        if MQTT_TLS_ENABLED:
            try:
                self.client.tls_set(ca_certs=MQTT_TLS_CA, certfile=TLS_CERT, keyfile=MQTT_TLS_KEY)
            except Exception:
                print('Failed to configure MQTT TLS; proceeding without TLS')
        self.client.connect(MQTT_BROKER, MQTT_PORT, 60)
        self.client.loop_start()

    def simulate_device(self, device_id):
        """
        Simulate a single IoT device sending telemetry.
        """
        # Register device
        response = self.auth.authenticate_device(device_id, 'securepass', '123456')
        if 'error' in response:
            print(f"Auth failed for {device_id}: {response['error']}")
            return

        token = response['token']
        print(f"{device_id} authenticated: {token}")

        # Simulate telemetry loop
        for _ in range(10):  # Send 10 packets
            telemetry = {
                'packet_size': random.randint(100, 1000),
                'latency': random.randint(10, 100),
                'cpu_usage': random.randint(20, 100)
            }

            # Check continuous verification
            if not self.auth.continuous_verification(device_id, telemetry):
                print(f"{device_id} denied access due to ZTA")
                self.logger.create_block({'device_id': device_id, 'event': 'access_denied', 'details': telemetry})
                continue

            # Publish via MQTT (simulated TLS)
            self.client.publish(f'iot/{device_id}/telemetry', str(telemetry))

            # Detect anomaly
            anomaly, score = self.detector.detect_anomaly(telemetry)
            if anomaly:
                print(f"Anomaly detected for {device_id}: {telemetry}")
                self.logger.create_block({'device_id': device_id, 'event': 'anomaly_detected', 'details': telemetry})
                # Simulate automated response: quarantine (log action)
                self.logger.create_block({'device_id': device_id, 'event': 'quarantined', 'details': 'Automated response'})
            else:
                self.logger.create_block({'device_id': device_id, 'event': 'normal_telemetry', 'details': telemetry})

            time.sleep(1)

    def run_simulation(self):
        """
        Run simulation for all devices.
        """
        print("Starting IoT Simulation...")
        start_time = time.time()
        for device in self.devices:
            self.simulate_device(device)
            if time.time() - start_time > SIM_DURATION:
                break
        self.client.loop_stop()
        print("Simulation complete. Check ledger.json for logs.")

if __name__ == "__main__":
    sim = IoTSimulator()
    sim.run_simulation()
