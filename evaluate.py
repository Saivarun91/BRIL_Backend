import numpy as np
import pandas as pd
from detector import detect_anomaly, optimize_threshold
from preprocessing import extract_features
from synthetic import generate_fall_events

# Calm normal activities only
NORMAL_CODES = ["A", "C", "D"]


def evaluate_model(df, label_col, sample_size=1000, threshold=None, optimize=True):
    """
    Enhanced evaluation with threshold optimization and better sampling
    """
    # Normal samples (calm activities)
    normal_df = df[df[label_col].isin(NORMAL_CODES)]
    
    # Use more samples for better evaluation
    normal_sample_size = min(sample_size, len(normal_df))
    normal_df = normal_df.sample(n=normal_sample_size, random_state=42)
    
    # Helper function to normalize synthetic features
    def normalize_synthetic_features(raw_features):
        """Convert raw synthetic features to normalized format"""
        class MockRow:
            def __init__(self, x, y, z, res):
                self.XAVG = x
                self.YAVG = y
                self.ZAVG = z
                self.RESULTANT = res
            def get(self, key, default):
                return getattr(self, key, default)
        
        mock_row = MockRow(raw_features[0], raw_features[1], raw_features[2], raw_features[3])
        return extract_features(mock_row)
    
    # Split into validation and test sets for threshold optimization
    if optimize and len(normal_df) > 200:
        val_size = len(normal_df) // 4
        val_normal_df = normal_df.iloc[:val_size]
        test_normal_df = normal_df.iloc[val_size:]
        
        # Create validation set with both normal and abnormal
        val_normal_features = [extract_features(row) for _, row in val_normal_df.iterrows()]
        val_abnormal_raw = generate_fall_events(n=val_size)
        val_abnormal_features = [normalize_synthetic_features(f) for f in val_abnormal_raw]
        val_features = val_normal_features + val_abnormal_features
        val_labels = [False] * len(val_normal_features) + [True] * len(val_abnormal_features)
        
        # Optimize threshold
        if threshold is None:
            threshold = optimize_threshold(val_features, val_labels)
    else:
        test_normal_df = normal_df
        if threshold is None:
            threshold = 0.3  # Default threshold

    TP = FP = TN = FN = 0

    # Test normal behaviour
    for _, row in test_normal_df.iterrows():
        features = extract_features(row)
        predicted_abnormal, _ = detect_anomaly(features, threshold)

        if predicted_abnormal:
            FP += 1
        else:
            TN += 1

    # Test synthetic fall events
    test_abnormal_size = len(test_normal_df)
    fall_events = generate_fall_events(n=test_abnormal_size)

    for raw_features in fall_events:
        # Normalize synthetic features
        normalized_features = normalize_synthetic_features(raw_features)
        predicted_abnormal, _ = detect_anomaly(normalized_features, threshold)

        if predicted_abnormal:
            TP += 1
        else:
            FN += 1

    total = TP + TN + FP + FN
    accuracy = (TP + TN) / total if total > 0 else 0
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    return {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "threshold": round(threshold, 4),
        "confusion_matrix": {"TP": TP, "FP": FP, "TN": TN, "FN": FN}
    }

