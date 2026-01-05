import pennylane as qml
import numpy as np

n_qubits = 4
dev = qml.device("default.qubit", wires=n_qubits)

@qml.qnode(dev)
def encode_quantum_state(features):
    """
    Enhanced quantum encoding: 4 features -> 4-qubit quantum state
    Uses angle encoding with improved entanglement structure
    """
    # Angle encoding for all 4 features
    for i in range(min(n_qubits, len(features))):
        qml.RY(features[i], wires=i)
    
    # Enhanced entanglement structure for better feature correlation
    # Create a ring of entanglement
    qml.CNOT(wires=[0, 1])
    qml.CNOT(wires=[1, 2])
    qml.CNOT(wires=[2, 3])
    qml.CNOT(wires=[3, 0])
    
    # Additional cross-entanglement for better feature mixing
    qml.CNOT(wires=[0, 2])
    qml.CNOT(wires=[1, 3])
    
    # Return state vector
    return qml.state()
