"""Train a simple IsolationForest anomaly model and save model + metadata.

Usage: python3 train_model.py
"""
import os
import time
import json
import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from config import ML_MODEL_PATH


def generate_sample_data(n_normal=200, n_anom=20):
    # Normal samples centered around smaller packet sizes and latency
    import numpy as np
    normal = {
        'packet_size': list((np.random.normal(200, 50, n_normal)).clip(1)),
        'latency': list((np.random.normal(30, 10, n_normal)).clip(1)),
        'cpu_usage': list((np.random.normal(40, 10, n_normal)).clip(0, 100))
    }
    # Anomalous samples
    anom = {
        'packet_size': list((np.random.normal(1500, 200, n_anom)).clip(1)),
        'latency': list((np.random.normal(200, 50, n_anom)).clip(1)),
        'cpu_usage': list((np.random.normal(90, 5, n_anom)).clip(0, 100))
    }
    df_normal = pd.DataFrame(normal)
    df_anom = pd.DataFrame(anom)
    df = pd.concat([df_normal, df_anom], ignore_index=True)
    return df


def main():
    print('Training anomaly model...')
    df = generate_sample_data()
    model = IsolationForest(contamination=0.05, random_state=42)
    model.fit(df)

    # Ensure directory exists
    model_dir = os.path.dirname(ML_MODEL_PATH)
    if model_dir and not os.path.exists(model_dir):
        os.makedirs(model_dir, exist_ok=True)

    joblib.dump(model, ML_MODEL_PATH)

    metadata = {
        'path': ML_MODEL_PATH,
        'trained_at': time.time(),
        'n_samples': len(df),
        'features': list(df.columns),
        'model': 'IsolationForest',
        'contamination': 0.05
    }
    meta_path = os.path.splitext(ML_MODEL_PATH)[0] + '_metadata.json'
    with open(meta_path, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f'Model saved to {ML_MODEL_PATH}')
    print(f'Metadata saved to {meta_path}')


if __name__ == '__main__':
    main()
