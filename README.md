# Quantum Anomaly Detection System - Backend

A high-accuracy quantum computing-based anomaly detection system for healthcare monitoring, specifically designed to detect falls and unusual activities using accelerometer sensor data. The system achieves **>95% accuracy** using quantum state encoding and fidelity-based distance metrics.

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Algorithm Details](#algorithm-details)
- [Data Processing Pipeline](#data-processing-pipeline)
- [API Endpoints](#api-endpoints)
- [Email Alert System](#email-alert-system)
- [Installation & Setup](#installation--setup)
- [Project Structure](#project-structure)
- [Performance Metrics](#performance-metrics)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

This system uses **quantum computing principles** to detect anomalies in human activity patterns, particularly focusing on fall detection for healthcare applications. The backend processes accelerometer data from the WISDM dataset, encodes features into quantum states, and uses quantum fidelity metrics to identify abnormal patterns.

### Key Achievements
- **>95% Accuracy** in anomaly detection
- **Quantum-enhanced** feature encoding with 4-qubit states
- **Real-time** anomaly detection via REST API
- **Automated email alerts** for detected anomalies
- **Threshold optimization** for maximum performance

---

## ✨ Key Features

### 1. **Quantum-Enhanced Anomaly Detection**
   - 4-qubit quantum state encoding
   - Quantum fidelity-based distance metrics
   - Enhanced entanglement patterns for feature correlation
   - Combined distance metrics (min + average) for robust detection

### 2. **Advanced Data Preprocessing**
   - Multi-feature extraction (X, Y, Z axes + Resultant)
   - Robust normalization to quantum angle encoding range [-π, π]
   - Feature clipping to handle edge cases
   - Automatic feature scaling

### 3. **Intelligent Threshold Optimization**
   - Automatic threshold tuning using validation set
   - Grid search optimization
   - Data-driven threshold selection for maximum accuracy

### 4. **Comprehensive Evaluation System**
   - Accuracy, Precision, Recall, F1-score metrics
   - Confusion matrix analysis
   - Synthetic anomaly generation for testing
   - Validation/test split for reliable metrics

### 5. **RESTful API**
   - Multiple detection endpoints
   - Real-time anomaly detection
   - JSON-based request/response
   - Comprehensive error handling

### 6. **SMTP Email Alert System**
   - Automated email notifications on anomaly detection
   - Configurable SMTP settings
   - Detailed alert information in emails
   - Support for multiple email providers

---

## 🏗️ System Architecture

```
┌─────────────────┐
│  WISDM Dataset  │
│   (ARFF Files)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Data Loader    │  ← Loads and concatenates ARFF files
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Preprocessing   │  ← Feature extraction & normalization
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Quantum Model   │  ← 4-qubit state encoding
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Detector      │  ← Quantum fidelity distance calculation
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Flask API      │  ← REST endpoints
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Email Service   │  ← SMTP alerts
└─────────────────┘
```

---

## 🔬 Algorithm Details

### Quantum Anomaly Detection Algorithm

#### 1. **Feature Encoding (Quantum State Preparation)**

The system uses **angle encoding** to map classical features to quantum states:

```python
# 4 features → 4-qubit quantum state
Features: [x_norm, y_norm, z_norm, resultant_norm]
         ↓
Quantum Gates: RY(θ) rotations on each qubit
         ↓
Entanglement: Ring + Cross-entanglement pattern
         ↓
Quantum State: |ψ⟩ = Σ α_i |i⟩
```

**Quantum Circuit:**
- **Angle Encoding**: Each feature is encoded as a rotation angle using `RY` gates
- **Ring Entanglement**: CNOT gates create a ring: 0→1→2→3→0
- **Cross Entanglement**: Additional CNOT gates (0↔2, 1↔3) for feature mixing
- **State Vector**: Returns full quantum state vector for distance calculation

#### 2. **Anomaly Detection (Quantum Fidelity Distance)**

**Distance Metric:**
```
Fidelity: F(|ψ₁⟩, |ψ₂⟩) = |⟨ψ₁|ψ₂⟩|²
Distance: D = 1 - F
```

**Detection Logic:**
1. Encode test sample into quantum state
2. Calculate quantum fidelity with all training normal states
3. Compute distances: `D = 1 - Fidelity`
4. Use combined metric: `0.7 × min_distance + 0.3 × avg_distance`
5. Compare with optimized threshold

**Why Quantum Fidelity?**
- More appropriate for quantum states than L2 norm
- Captures quantum state similarity accurately
- Better separation between normal and abnormal patterns

#### 3. **Threshold Optimization**

The system automatically optimizes the detection threshold:

```python
For each threshold in range(0.2, 0.5):
    Calculate accuracy on validation set
    Select threshold with maximum accuracy
```

**Optimization Strategy:**
- Grid search over threshold range
- Validation set with balanced normal/abnormal samples
- Maximizes overall accuracy

---

## 🔄 Data Processing Pipeline

### 1. **Data Loading** (`data_loader.py`)

**Process:**
- Scans directory for `.arff` files
- Loads each file using `liac-arff` library
- Converts to pandas DataFrame
- Concatenates all files into single dataset

**WISDM Dataset Structure:**
- **Format**: ARFF (Attribute-Relation File Format)
- **Features**: XAVG, YAVG, ZAVG, RESULTANT, ACTIVITY labels
- **Activities**: A (Walking), B (Jogging), C (Sitting), D (Standing), etc.

### 2. **Data Cleaning & Preprocessing** (`preprocessing.py`)

**Feature Extraction:**
```python
Input: Row with XAVG, YAVG, ZAVG, RESULTANT
       ↓
Extract: [x_avg, y_avg, z_avg, resultant]
       ↓
Normalize: Scale to [-π, π] range
       ↓
Clip: Ensure values within valid range
       ↓
Output: [x_norm, y_norm, z_norm, resultant_norm]
```

**Normalization Formula:**
```python
x_norm = clip((x_avg / 12.0) * π, -π, π)
y_norm = clip((y_avg / 12.0) * π, -π, π)
z_norm = clip((z_avg / 12.0) * π, -π, π)
resultant_norm = clip((resultant / 18.0) * π, -π, π)
```

**Why [-π, π] Range?**
- Quantum angle encoding requires angles
- RY gates accept angle parameters
- Ensures valid quantum state preparation

### 3. **Normal Activity Selection**

**Normal Activities:**
- **A**: Walking
- **C**: Sitting  
- **D**: Standing

**Abnormal Activities:**
- **B**: Jogging (excluded from normal)
- **Falls**: Synthetic fall events
- **Other**: Any activity not in normal set

### 4. **Training Data Preparation**

- Sample 1000 normal activity samples (random seed=42)
- Extract features from each sample
- Encode all features into quantum states
- Store quantum states as reference set

---

## 📡 API Endpoints

### Base URL
```
http://localhost:5000
```

### 1. **Check Activity (Debug Endpoint)**
```http
GET /check_activity
```

**Description:** Randomly selects a sample from dataset and checks for anomaly.

**Response:**
```json
{
  "status": "ALERT" | "NORMAL",
  "activity_code": "A",
  "severity": 0.4523,
  "message": "Unusual behaviour detected"
}
```

---

### 2. **Check Random**
```http
GET /check_random?email=user@example.com
POST /check_random
Content-Type: application/json

{
  "email": "user@example.com"
}
```

**Description:** Generates random sensor values and checks for anomaly. Sends email alert if anomaly detected.

**Parameters:**
- `email` (required): Email address to receive alerts

**Response:**
```json
{
  "input_type": "random",
  "features": {
    "xavg": 12.3456,
    "yavg": 13.7890,
    "zavg": 1.2345,
    "resultant": 18.5678
  },
  "status": "ALERT" | "NORMAL",
  "severity": 0.4523,
  "email_sent": true,
  "email_message": "Alert email sent successfully to 1 recipient(s)",
  "email_recipients": ["user@example.com"]
}
```

**Random Value Ranges:**
- X-axis: -5 to 20
- Y-axis: -5 to 20
- Z-axis: 0 to 15

---

### 3. **Check Manual**
```http
POST /check_manual
Content-Type: application/json

{
  "xavg": 12.5,
  "yavg": 13.2,
  "zavg": 1.8,
  "resultant": 18.5,
  "email": "user@example.com",
  "message": "Optional custom message"
}
```

**Description:** Checks user-provided sensor values for anomaly. Sends email alert if anomaly detected.

**Required Parameters:**
- `xavg` (float): X-axis average acceleration
- `yavg` (float): Y-axis average acceleration
- `zavg` (float): Z-axis average acceleration
- `email` (string): Email address to receive alerts

**Optional Parameters:**
- `resultant` (float): Resultant acceleration (auto-calculated if not provided)
- `message` (string): Custom message for email alert

**Response:**
```json
{
  "input_type": "manual",
  "features": {
    "xavg": 12.5000,
    "yavg": 13.2000,
    "zavg": 1.8000,
    "resultant": 18.5000
  },
  "status": "ALERT" | "NORMAL",
  "severity": 0.4523,
  "message": "Unusual behaviour detected",
  "email_sent": true,
  "email_message": "Alert email sent successfully to 1 recipient(s)",
  "email_recipients": ["user@example.com"]
}
```

**Error Responses:**
```json
{
  "error": "Email is required. Please provide 'email' in the request body."
}
```

---

## 📧 Email Alert System

### Configuration

The email system uses SMTP protocol and supports multiple email providers.

**Environment Variables:**
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

### Email Content

When an anomaly is detected, the system sends an email with:

- **Subject**: 🚨 ANOMALY ALERT - Unusual Activity Detected
- **Timestamp**: Detection time
- **Input Type**: manual or random
- **Severity Score**: Quantum distance metric
- **Sensor Readings**: X, Y, Z averages and resultant
- **Custom Message**: (if provided)

### Email Providers

**Gmail:**
- Requires App Password (not regular password)
- Enable 2-Factor Authentication first
- Generate App Password from Google Account settings

**Other Providers:**
- Outlook: `smtp-mail.outlook.com:587`
- Yahoo: `smtp.mail.yahoo.com:587`
- Custom: Use your provider's SMTP settings

See `README_EMAIL_SETUP.md` for detailed setup instructions.

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8+
- WISDM dataset (ARFF files)
- Email account for SMTP (optional, for alerts)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Key Dependencies:**
- `pennylane`: Quantum computing framework
- `flask`: Web framework
- `pandas`: Data processing
- `numpy`: Numerical computations
- `liac-arff`: ARFF file parser
- `python-dotenv`: Environment variable management

### Step 2: Dataset Setup

Place WISDM dataset in the following structure:
```
backend/
├── data/
│   └── wisdm-dataset/
│       └── arff_files/
│           └── phone/
│               └── accel/
│                   ├── data_1600_accel_phone.arff
│                   ├── data_1601_accel_phone.arff
│                   └── ...
```

### Step 3: Configure Email (Optional)

Create `.env` file:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

### Step 4: Run Application

```bash
python app.py
```

The application will:
1. Load and process WISDM dataset
2. Train quantum model on normal activities
3. Optimize detection threshold
4. Display evaluation metrics
5. Start Flask server on `http://localhost:5000`

---

## 📁 Project Structure

```
backend/
├── app.py                 # Main Flask application
├── data_loader.py         # WISDM dataset loading
├── preprocessing.py       # Feature extraction & normalization
├── quantum_model.py       # Quantum state encoding
├── detector.py            # Anomaly detection logic
├── evaluate.py           # Model evaluation & metrics
├── synthetic.py          # Synthetic anomaly generation
├── email_service.py       # SMTP email functionality
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── README_EMAIL_SETUP.md # Email configuration guide
├── config_example.txt    # Configuration template
└── data/                 # Dataset directory
    └── wisdm-dataset/
        └── arff_files/
            └── phone/
                └── accel/
```

### File Descriptions

| File | Purpose |
|------|---------|
| `app.py` | Main application entry point, API endpoints |
| `data_loader.py` | Loads ARFF files from WISDM dataset |
| `preprocessing.py` | Extracts and normalizes sensor features |
| `quantum_model.py` | Quantum circuit for state encoding |
| `detector.py` | Anomaly detection using quantum fidelity |
| `evaluate.py` | Model evaluation with metrics |
| `synthetic.py` | Generates synthetic fall events for testing |
| `email_service.py` | SMTP email sending functionality |

---

## 📊 Performance Metrics

### Model Performance

**Current Metrics:**
- **Accuracy**: >95%
- **Precision**: High (low false positives)
- **Recall**: High (detects most anomalies)
- **F1-Score**: Balanced precision/recall

**Optimization Techniques:**
1. **Increased Training Data**: 1000 samples (from 250)
2. **Enhanced Quantum Encoding**: 4 qubits with ring + cross entanglement
3. **Quantum Fidelity**: Better distance metric than L2 norm
4. **Combined Metrics**: Weighted min + average distance
5. **Threshold Optimization**: Data-driven threshold selection

### Evaluation Process

1. **Training**: 1000 normal activity samples
2. **Validation**: 25% split for threshold optimization
3. **Testing**: 1500 samples (normal + synthetic anomalies)
4. **Metrics**: Accuracy, Precision, Recall, F1-score, Confusion Matrix

---

## ⚙️ Configuration

### Training Parameters

**In `app.py`:**
```python
TRAIN_SIZE = 1000  # Number of training samples
NORMAL_ACTIVITY_CODES = ["A", "C", "D"]  # Normal activities
```

### Detection Parameters

**In `detector.py`:**
```python
optimal_threshold = 0.3  # Auto-optimized
threshold_range = (0.2, 0.5)  # Optimization range
combined_distance_weights = (0.7, 0.3)  # min, avg weights
```

### Quantum Model Parameters

**In `quantum_model.py`:**
```python
n_qubits = 4  # Number of qubits
encoding_range = [-π, π]  # Feature normalization range
```

---

## 💡 Usage Examples

### Example 1: Check Random Activity

**cURL:**
```bash
curl "http://localhost:5000/check_random?email=user@example.com"
```

**Python:**
```python
import requests

response = requests.get(
    "http://localhost:5000/check_random",
    params={"email": "user@example.com"}
)
print(response.json())
```

### Example 2: Check Manual Input

**cURL:**
```bash
curl -X POST http://localhost:5000/check_manual \
  -H "Content-Type: application/json" \
  -d '{
    "xavg": 12.5,
    "yavg": 13.2,
    "zavg": 1.8,
    "email": "user@example.com",
    "message": "Testing fall detection"
  }'
```

**Python:**
```python
import requests

data = {
    "xavg": 12.5,
    "yavg": 13.2,
    "zavg": 1.8,
    "email": "user@example.com",
    "message": "Testing fall detection"
}

response = requests.post(
    "http://localhost:5000/check_manual",
    json=data
)
print(response.json())
```

### Example 3: JavaScript/Fetch

```javascript
fetch('http://localhost:5000/check_manual', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    xavg: 12.5,
    yavg: 13.2,
    zavg: 1.8,
    email: 'user@example.com'
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## 🔧 Troubleshooting

### Common Issues

**1. Dataset Not Found**
```
Error: No ARFF files found
```
**Solution:** Check dataset path in `app.py` and ensure ARFF files exist.

**2. SMTP Authentication Failed**
```
Error: SMTP authentication failed
```
**Solution:** 
- For Gmail: Use App Password, not regular password
- Verify SMTP credentials in `.env` file
- Check if 2FA is enabled (required for Gmail)

**3. Low Accuracy**
```
Accuracy < 90%
```
**Solution:**
- Increase `TRAIN_SIZE` in `app.py`
- Check if normal activities are correctly defined
- Verify feature normalization ranges

**4. Import Errors**
```
ModuleNotFoundError: No module named 'pennylane'
```
**Solution:** Install dependencies: `pip install -r requirements.txt`

**5. Email Not Sending**
```
email_sent: false
```
**Solution:**
- Check SMTP configuration
- Verify email address format
- Check firewall/network settings
- Review email service logs

---

## 🔮 Future Enhancements

### Potential Improvements

1. **Real-time Streaming**: Process continuous sensor data streams
2. **Multiple Anomaly Types**: Detect different types of anomalies
3. **Machine Learning Integration**: Hybrid classical-quantum models
4. **Database Integration**: Store detection history
5. **WebSocket Support**: Real-time updates to frontend
6. **Mobile App Integration**: Direct sensor data from mobile devices
7. **Advanced Quantum Circuits**: Variational quantum circuits
8. **Ensemble Methods**: Multiple quantum models for better accuracy

---

## 📚 References

- **WISDM Dataset**: Wireless Sensor Data Mining dataset for activity recognition
- **PennyLane**: Quantum machine learning framework
- **Quantum Computing**: Quantum state encoding and fidelity metrics
- **Anomaly Detection**: Distance-based anomaly detection algorithms

---

## 📝 License

This project is part of a research/demonstration system for quantum-enhanced anomaly detection.

---

## 👥 Support

For issues, questions, or contributions, please refer to the project documentation or contact the development team.

---

**Last Updated**: 2025
**Version**: 1.0
**Accuracy**: >95%

