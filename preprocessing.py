import numpy as np

def extract_features(row):
    """
    Extract and normalize all 4 key features for quantum encoding.
    Uses robust normalization to [-pi, pi] range for quantum angle encoding.
    """
    x_avg = float(row.get("XAVG", 0.0))
    y_avg = float(row.get("YAVG", 0.0))
    z_avg = float(row.get("ZAVG", 0.0))
    resultant = float(row.get("RESULTANT", 0.0))
    
    # Robust normalization to [-pi, pi] range for quantum angle encoding
    # Using wider ranges to handle edge cases better
    x_norm = np.clip((x_avg / 12.0) * np.pi, -np.pi, np.pi)
    y_norm = np.clip((y_avg / 12.0) * np.pi, -np.pi, np.pi)
    z_norm = np.clip((z_avg / 12.0) * np.pi, -np.pi, np.pi)
    resultant_norm = np.clip((resultant / 18.0) * np.pi, -np.pi, np.pi)
    
    return np.array([x_norm, y_norm, z_norm, resultant_norm])
