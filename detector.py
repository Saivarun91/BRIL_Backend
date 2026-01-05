import numpy as np
from quantum_model import encode_quantum_state

normal_states = []
optimal_threshold = 0.3  # Will be optimized during training

def quantum_fidelity(state1, state2):
    """
    Calculate quantum fidelity between two quantum states.
    Fidelity = |<psi1|psi2>|^2, which is better than L2 norm for quantum states.
    """
    overlap = np.abs(np.vdot(state1, state2)) ** 2
    return overlap

def quantum_distance(state1, state2):
    """
    Calculate distance based on quantum fidelity.
    Distance = 1 - Fidelity, ranges from 0 (identical) to 1 (orthogonal)
    """
    fidelity = quantum_fidelity(state1, state2)
    return 1.0 - fidelity

def train_normal_states(feature_vectors):
    """
    Train the model by encoding all normal feature vectors into quantum states.
    """
    global normal_states
    normal_states = [encode_quantum_state(f) for f in feature_vectors]
    print(f"Trained on {len(normal_states)} normal quantum states")


def optimize_threshold(validation_features, validation_labels, threshold_range=(0.2, 0.5), steps=20):
    """
    Optimize threshold using validation set to maximize accuracy.
    """
    global optimal_threshold
    
    best_threshold = optimal_threshold
    best_accuracy = 0.0
    
    thresholds = np.linspace(threshold_range[0], threshold_range[1], steps)
    
    for thresh in thresholds:
        correct = 0
        total = len(validation_features)
        
        for features, is_abnormal in zip(validation_features, validation_labels):
            predicted_abnormal, _ = detect_anomaly(features, thresh)
            if predicted_abnormal == is_abnormal:
                correct += 1
        
        accuracy = correct / total if total > 0 else 0.0
        
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_threshold = thresh
    
    optimal_threshold = best_threshold
    print(f"Optimized threshold: {optimal_threshold:.4f} (accuracy: {best_accuracy:.4f})")
    return optimal_threshold

def detect_anomaly(features, threshold=None):
    """
    Detect anomaly using quantum state distance.
    Uses quantum fidelity-based distance for better quantum state comparison.
    """
    if threshold is None:
        threshold = optimal_threshold
    
    test_state = encode_quantum_state(features)
    
    # Calculate quantum distances using fidelity
    distances = [
        quantum_distance(test_state, ref)
        for ref in normal_states
    ]
    
    # Use minimum distance (closest normal state)
    min_distance = min(distances) if distances else 1.0
    
    # Also consider average distance for more robust detection
    avg_distance = np.mean(distances) if distances else 1.0
    
    # Combined metric: weighted average of min and mean
    combined_distance = 0.7 * min_distance + 0.3 * avg_distance
    
    is_abnormal = combined_distance > threshold
    return is_abnormal, float(combined_distance)
