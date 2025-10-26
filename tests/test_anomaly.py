"""Standalone test for anomaly detection logic (runnable without pytest).

This trains a small model in a temp directory and asserts that a clearly anomalous sample is detected.
"""
import os
import tempfile
import importlib
import json

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in __import__('sys').path:
    __import__('sys').path.insert(0, project_root)

from anomaly_detection import AnomalyDetector
from config import ML_MODEL_PATH, ANOMALY_THRESHOLD


def run_test():
    tmpdir = tempfile.mkdtemp(prefix='ns_anom_')
    tmp_model = os.path.join(tmpdir, 'anomaly_model.pkl')
    # Monkeypatch config path
    cfg = importlib.import_module('config')
    cfg.ML_MODEL_PATH = tmp_model

    detector = AnomalyDetector()

    normal_sample = {'packet_size': 150, 'latency': 15, 'cpu_usage': 25}
    anomalous_sample = {'packet_size': 2000, 'latency': 200, 'cpu_usage': 99}

    normal_flag, normal_score = detector.detect_anomaly(normal_sample)
    anomalous_flag, anomalous_score = detector.detect_anomaly(anomalous_sample)

    print('normal_score', normal_score, 'normal_flag', normal_flag)
    print('anomalous_score', anomalous_score, 'anomalous_flag', anomalous_flag)

    assert not normal_flag, 'Normal sample flagged as anomaly'
    assert anomalous_flag, 'Anomalous sample not detected'


if __name__ == '__main__':
    run_test()
