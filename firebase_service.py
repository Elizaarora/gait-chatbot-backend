# import firebase_admin
# from firebase_admin import credentials, db
# import statistics

# # Initialize Firebase app
# def init_firebase():
#     """
#     Initializes Firebase connection using local serviceAccountKey.json
#     """
#     try:
#         firebase_admin.get_app()
#     except ValueError:
#         cred = credentials.Certificate("serviceAccountKey.json")
#         firebase_admin.initialize_app(cred, {
#             "databaseURL": "https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com/"
#         })

# def get_gait_data():
#     """
#     Fetches gaitData list from Firebase and returns:
#     - last record
#     - second last record
#     - average of last 20 records
#     """
#     init_firebase()

#     ref = db.reference("/gaitData")
#     data = ref.get()

#     if not data:
#         return None

#     # Convert dict → sorted list by timestamp
#     records = list(data.values())
#     records = sorted(records, key=lambda x: x["timestamp"])

#     last = records[-1]
#     second_last = records[-2] if len(records) >= 2 else None

#     # Take last 20 or available records
#     recent = records[-20:] if len(records) >= 20 else records

#     avg_scores = {}

#     fields = [
#         "cadence", "equilibriumScore", "frequency", "kneeForce", "posturalSway",
#         "stepWidth", "steps", "strideLength", "walkingSpeed"
#     ]

#     for f in fields:
#         try:
#             avg_scores[f] = statistics.mean([r.get(f, 0) for r in recent])
#         except:
#             avg_scores[f] = 0

#     # Simple classification rule
#     avg_gait_score = (
#         avg_scores["equilibriumScore"] * 20 +
#         avg_scores["walkingSpeed"] * 10 +
#         avg_scores["strideLength"] * 15 -
#         avg_scores["posturalSway"] * 5
#     )

#     if avg_gait_score > 70:
#         classification = "Excellent"
#     elif avg_gait_score > 55:
#         classification = "Healthy"
#     elif avg_gait_score > 40:
#         classification = "Moderately Healthy"
#     elif avg_gait_score > 30:
#         classification = "Needs Improvement"
#     else:
#         classification = "Risky"

#     return {
#         "lastRecord": last,
#         "secondLastRecord": second_last,
#         "average_scores": avg_scores,
#         "avgClassificationLast20": classification,
#         "avgGaitScoreLast20": avg_gait_score
#     }







# import firebase_admin
# from firebase_admin import credentials, db

# # Initialize Firebase (only once in your project)
# if not firebase_admin._apps:
#     cred = credentials.Certificate("serviceAccountKey.json")
#     firebase_admin.initialize_app(cred, {
#         'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'
#     })

# def get_gait_data():
#     ref = db.reference('gaitData')
#     data = ref.get()

#     records = []
#     if data:
#         for key, value in data.items():
#             # ensure every record has a timestamp
#             value['timestamp'] = value.get('timestamp', 0)
#             records.append(value)

#     # sort records by timestamp safely
#     records = sorted(records, key=lambda x: x['timestamp'])

#     # return as a dict for easier use
#     return {
#         "lastRecord": records[-1] if records else None,
#         "allRecords": records
#     }
import firebase_admin
from firebase_admin import credentials, db
import numpy as np

# Initialize Firebase only once
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")  # <-- path to your JSON
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'  # <-- your DB URL
    })

def get_gait_data(firebase_path="gaitData"):
    """
    Fetch the latest gait records from Firebase and compute simple stats.
    """
    ref = db.reference(firebase_path)
    data = ref.get()

    if not data:
        return None

    # Convert dict → list and ensure timestamp exists
    records = [dict(r, timestamp=r.get("timestamp", 0)) for r in data.values()]
    
    # Sort records by timestamp
    records.sort(key=lambda x: x["timestamp"])

    # Last record
    last_record = records[-1]

    # Last 20 records for average calculation
    last20 = records[-20:] if len(records) >= 20 else records

    # Compute a simple average gaitScore if exists
    gait_scores = [r.get("gaitScore", 0) for r in last20]
    avg_score = float(np.mean(gait_scores)) if gait_scores else 0.0

    # Classification based on avg_score
    if avg_score >= 60:
        avg_class = "Excellent"
    elif avg_score >= 50:
        avg_class = "Healthy"
    elif avg_score >= 40:
        avg_class = "Moderately Healthy"
    else:
        avg_class = "Needs Improvement"

    return {
        "lastRecord": last_record,
        "average_scores": {
            "avgGaitScoreLast20": avg_score,
            "avgClassificationLast20": avg_class
        },
        "allRecords": records
    }
