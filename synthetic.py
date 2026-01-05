import numpy as np

def generate_fall_events(n=500):
    """
    Simulate EXTREME fall-like abnormal events.
    These represent high-risk, clearly separable falls
    suitable for healthcare monitoring.
    """
    events = []

    for _ in range(n):
        # Extreme fall characteristics:
        # - Very high lateral acceleration
        # - Sudden loss of vertical stability (low Z)
        xavg = np.random.uniform(10.0, 18.0)
        yavg = np.random.uniform(10.0, 18.0)
        zavg = np.random.uniform(0.5, 2.0)   # strong gravity disruption

        resultant = np.sqrt(xavg**2 + yavg**2 + zavg**2)
        events.append(np.array([xavg, yavg, zavg, resultant]))

    return events


def generate_heart_rate_events(n=500):
    """
    Simulate extreme physiological stress events.
    These represent abnormal internal states with
    minimal movement but abnormal body response.
    """
    events = []

    for _ in range(n):
        # Low movement but physiological abnormality
        xavg = np.random.uniform(0.0, 1.5)
        yavg = np.random.uniform(0.0, 1.5)
        zavg = np.random.uniform(9.5, 11.5)  # sustained gravity, stress state

        resultant = np.sqrt(xavg**2 + yavg**2 + zavg**2)
        events.append(np.array([xavg, yavg, zavg, resultant]))

    return events
