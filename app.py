import os
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS

from data_loader import load_wisdm_from_folder
from preprocessing import extract_features
from detector import train_normal_states, detect_anomaly
from evaluate import evaluate_model
from email_service import send_alert_email, get_recipient_emails

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# -------------------------------------------------
# PATH SETUP
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FOLDER = os.path.join(
    BASE_DIR,
    "data",
    "wisdm-dataset",
    "arff_files",
    "phone",
    "accel"
)

# -------------------------------------------------
# LOAD DATASET
# -------------------------------------------------
print("Loading dataset...")
df = load_wisdm_from_folder(DATA_FOLDER)

print("Columns found:", df.columns.tolist())

# -------------------------------------------------
# ACTIVITY LABEL COLUMN
# -------------------------------------------------
label_col = "ACTIVITY" if "ACTIVITY" in df.columns else "class"
print("Unique activity labels:", df[label_col].unique())

# -------------------------------------------------
# DEFINE NORMAL ACTIVITIES (WISDM LETTER CODES)
# A: Walking, B: Jogging, C: Sitting, D: Standing
# -------------------------------------------------
NORMAL_ACTIVITY_CODES = ["A", "C", "D"]

normal_df = df[df[label_col].isin(NORMAL_ACTIVITY_CODES)]
print(f"Normal samples found: {len(normal_df)}")

if len(normal_df) == 0:
    raise RuntimeError("❌ No normal samples found. Check dataset mapping.")

# -------------------------------------------------
# TRAIN QUANTUM MODEL (INCREASED SIZE FOR BETTER ACCURACY)
# -------------------------------------------------
# Increased training size for better model performance
TRAIN_SIZE = min(1000, len(normal_df))
normal_df_train = normal_df.sample(n=TRAIN_SIZE, random_state=42)

normal_features = [
    extract_features(row)
    for _, row in normal_df_train.iterrows()
]

train_normal_states(normal_features)
print(f"Quantum model trained on {len(normal_features)} samples")

# -------------------------------------------------
# EVALUATE MODEL (ACCURACY, PRECISION, RECALL)
# -------------------------------------------------
print("\nEvaluating quantum anomaly detector...")
metrics = evaluate_model(
    df=df,
    label_col=label_col,
    sample_size=1500,  # Increased sample size for more reliable evaluation
    optimize=True  # Enable threshold optimization
)

print("Evaluation Results:")
print(f"Accuracy  : {metrics['accuracy']:.3f}")
print(f"Precision : {metrics['precision']:.3f}")
print(f"Recall    : {metrics['recall']:.3f}")
print(f"F1-score  : {metrics['f1_score']:.3f}")
print("Confusion Matrix:", metrics["confusion_matrix"])

# -------------------------------------------------
# API: CHECK DATASET SAMPLE (DEBUG)
# -------------------------------------------------
@app.route("/check_activity")
def check_activity():
    test_row = df.sample(n=1).iloc[0]
    features = extract_features(test_row)

    abnormal, distance = detect_anomaly(features)

    return jsonify({
        "status": "ALERT" if abnormal else "NORMAL",
        "activity_code": test_row[label_col],
        "severity": distance,
        "message": "Unusual behaviour detected" if abnormal else "Activity is normal"
    })

# -------------------------------------------------
# API: RANDOM INPUT (NO DATASET)
# User provides only email, system generates random sensor values
# -------------------------------------------------
@app.route("/check_random", methods=["GET", "POST"])
def check_random():
    # Get email from query parameter (GET) or request body (POST)
    if request.method == "POST":
        data = request.json or {}
        user_email = data.get("email")
    else:
        user_email = request.args.get("email")
    
    # Email is required
    if not user_email or not user_email.strip():
        return jsonify({
            "error": "Email is required. Please provide 'email' parameter."
        }), 400
    
    user_email = user_email.strip()
    
    # Generate random sensor values in a wide range
    xavg = np.random.uniform(-5, 20)
    yavg = np.random.uniform(-5, 20)
    zavg = np.random.uniform(0, 15)
    resultant = np.sqrt(xavg**2 + yavg**2 + zavg**2)

    # Normalize features using extract_features
    class MockRow:
        def __init__(self, x, y, z, res):
            self.XAVG = x
            self.YAVG = y
            self.ZAVG = z
            self.RESULTANT = res
        def get(self, key, default):
            return getattr(self, key, default)
    
    mock_row = MockRow(xavg, yavg, zavg, resultant)
    features = extract_features(mock_row)

    abnormal, distance = detect_anomaly(features)
    
    # Prepare response
    response_data = {
        "input_type": "random",
        "features": {
            "xavg": round(xavg, 4),
            "yavg": round(yavg, 4),
            "zavg": round(zavg, 4),
            "resultant": round(resultant, 4)
        },
        "status": "ALERT" if abnormal else "NORMAL",
        "severity": round(distance, 4)
    }
    
    # Send email alert if anomaly detected
    if abnormal:
        email_result = send_alert_email(
            recipient_emails=[user_email],
            features=response_data["features"],
            severity=distance,
            input_type="random"
        )
        response_data["email_sent"] = email_result["success"]
        response_data["email_message"] = email_result["message"]
        if email_result.get("recipients"):
            response_data["email_recipients"] = email_result["recipients"]
    
    return jsonify(response_data)

# -------------------------------------------------
# API: MANUAL INPUT (POSTMAN / FRONTEND)
# User provides sensor values and email
# -------------------------------------------------
@app.route("/check_manual", methods=["POST"])
def check_manual():
    data = request.json

    if not data:
        return jsonify({
            "error": "Request body is required. Please provide: xavg, yavg, zavg, email, and optionally resultant and message"
        }), 400

    try:
        xavg = float(data["xavg"])
        yavg = float(data["yavg"])
        zavg = float(data["zavg"])
        resultant = float(data.get("resultant", np.sqrt(xavg**2 + yavg**2 + zavg**2)))
        # Email is required
        user_email = data.get("email")
        custom_message = data.get("message", None)
    except KeyError as e:
        missing_field = str(e).strip("'")
        return jsonify({
            "error": f"Missing required field: {missing_field}. Required: xavg, yavg, zavg, email"
        }), 400
    except ValueError:
        return jsonify({
            "error": "Invalid input. xavg, yavg, zavg, and resultant must be valid numbers."
        }), 400

    # Validate email is provided
    if not user_email or not user_email.strip():
        return jsonify({
            "error": "Email is required. Please provide 'email' in the request body."
        }), 400
    
    user_email = user_email.strip()

    # Normalize features using extract_features
    class MockRow:
        def __init__(self, x, y, z, res):
            self.XAVG = x
            self.YAVG = y
            self.ZAVG = z
            self.RESULTANT = res
        def get(self, key, default):
            return getattr(self, key, default)
    
    mock_row = MockRow(xavg, yavg, zavg, resultant)
    features = extract_features(mock_row)

    abnormal, distance = detect_anomaly(features)
    
    # Prepare response
    response_data = {
        "input_type": "manual",
        "features": {
            "xavg": round(xavg, 4),
            "yavg": round(yavg, 4),
            "zavg": round(zavg, 4),
            "resultant": round(resultant, 4)
        },
        "status": "ALERT" if abnormal else "NORMAL",
        "severity": round(distance, 4),
        "message": "Unusual behaviour detected" if abnormal else "Activity is normal"
    }
    
    # Send email alert if anomaly detected
    if abnormal:
        email_result = send_alert_email(
            recipient_emails=[user_email],
            features=response_data["features"],
            severity=distance,
            input_type="manual",
            custom_message=custom_message
        )
        response_data["email_sent"] = email_result["success"]
        response_data["email_message"] = email_result["message"]
        if email_result.get("recipients"):
            response_data["email_recipients"] = email_result["recipients"]
    
    return jsonify(response_data)


# -------------------------------------------------
# RUN SERVER
# -------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
