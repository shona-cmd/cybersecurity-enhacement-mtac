import logging
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import os
from config import ANOMALY_THRESHOLD, ML_MODEL_PATH

logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


class AnomalyDetector:
    def __init__(self):
        self.model = None
        self.load_or_train_model()

    def load_or_train_model(self):
        """Load model if present; otherwise train a small default model and persist it.

        This is a safe, idempotent initializer: exceptions are logged and raised.
        """
        try:
            if os.path.exists(ML_MODEL_PATH):
                logger.info(f"Loading anomaly model from {ML_MODEL_PATH}")
                self.model = joblib.load(ML_MODEL_PATH)
            else:
                logger.info("No model found, training default IsolationForest model")
                # Simulate training with sample IoT data (e.g., from ToN-IoT dataset)
                data = {
                    'packet_size': [100, 150, 200, 250, 300, 1000],  # Anomalous large packet
                    'latency': [10, 12, 15, 18, 20, 50],  # Anomalous high latency
                    'cpu_usage': [20, 25, 30, 35, 40, 90]  # Anomalous high CPU
                }
                df = pd.DataFrame(data)
                self.model = IsolationForest(contamination=0.1, random_state=42)
                self.model.fit(df)
                # Ensure models directory exists
                model_dir = os.path.dirname(ML_MODEL_PATH)
                if model_dir and not os.path.exists(model_dir):
                    os.makedirs(model_dir, exist_ok=True)
                joblib.dump(self.model, ML_MODEL_PATH)
                logger.info(f"Model trained and saved to {ML_MODEL_PATH}")
        except Exception as e:
            logger.exception("Failed to load or train anomaly model")
            raise

    def detect_anomaly(self, telemetry_data):
        """
        Detect anomalies in IoT telemetry data.
        :param telemetry_data: dict with keys like 'packet_size', 'latency', 'cpu_usage'
        :return: (is_anomaly: bool, score: float)
        """
        if self.model is None:
            logger.error("Model not initialized")
            raise RuntimeError("Anomaly model not available")

        df = pd.DataFrame([telemetry_data])
        # decision_function returns anomaly score: lower -> more anomalous
        score = float(self.model.decision_function(df)[0])
        # Use the model's predict() which returns -1 for anomalies and 1 for normal
        pred = int(self.model.predict(df)[0])
        is_anomaly = pred == -1
        logger.debug(f"Telemetry: {telemetry_data} score={score} predict={pred} anomaly={is_anomaly}")
        return is_anomaly, score


if __name__ == "__main__":
    detector = AnomalyDetector()
    sample_data = {'packet_size': 1000, 'latency': 50, 'cpu_usage': 90}  # Anomalous
    anomaly, score = detector.detect_anomaly(sample_data)
    print(f"Anomaly Detected: {anomaly}, Score: {score}")
