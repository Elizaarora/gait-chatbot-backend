
# import firebase_admin
# from firebase_admin import credentials, db
# import numpy as np

# # Initialize Firebase only once
# if not firebase_admin._apps:
#     cred = credentials.Certificate("serviceAccountKey.json")  # <-- path to your JSON
#     firebase_admin.initialize_app(cred, {
#         'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'  # <-- your DB URL
#     })

# def get_gait_data(firebase_path="gaitData"):
#     """
#     Fetch the latest gait records from Firebase and compute simple stats.
#     """
#     ref = db.reference(firebase_path)
#     data = ref.get()

#     if not data:
#         return None

#     # Convert dict → list and ensure timestamp exists
#     records = [dict(r, timestamp=r.get("timestamp", 0)) for r in data.values()]
    
#     # Sort records by timestamp
#     records.sort(key=lambda x: x["timestamp"])

#     # Last record
#     last_record = records[-1]

#     # Last 20 records for average calculation
#     last20 = records[-20:] if len(records) >= 20 else records

#     # Compute a simple average gaitScore if exists
#     gait_scores = [r.get("gaitScore", 0) for r in last20]
#     avg_score = float(np.mean(gait_scores)) if gait_scores else 0.0

#     # Classification based on avg_score
#     if avg_score >= 60:
#         avg_class = "Excellent"
#     elif avg_score >= 50:
#         avg_class = "Healthy"
#     elif avg_score >= 40:
#         avg_class = "Moderately Healthy"
#     else:
#         avg_class = "Needs Improvement"

#     return {
#         "lastRecord": last_record,
#         "average_scores": {
#             "avgGaitScoreLast20": avg_score,
#             "avgClassificationLast20": avg_class
#         },
#         "allRecords": records
#     }

# import firebase_admin
# from firebase_admin import credentials, db

# # Initialize Firebase only once
# if not firebase_admin._apps:
#     cred = credentials.Certificate("serviceAccountKey.json")
#     firebase_admin.initialize_app(cred, {
#         'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'
#     })

# def get_gait_data(firebase_path="/gaitData"):
#     """
#     Fetch all gait records AND the average_scores node from Firebase.
#     Returns the latest record, all records, and average scores.
#     """
#     try:
#         # Fetch gaitData records
#         ref = db.reference(firebase_path)
#         data = ref.get()

#         # Fetch average_scores separately
#         avg_ref = db.reference("/average_scores")
#         avg_data = avg_ref.get()

#         if not data:
#             return {
#                 "lastRecord": None,
#                 "allRecords": [],
#                 "recordCount": 0,
#                 "averageScores": avg_data or {}
#             }

#         # Convert dict to list and ensure timestamp exists
#         records = []
#         for key, value in data.items():
#             if isinstance(value, dict):
#                 value['recordId'] = key
#                 value['timestamp'] = value.get('timestamp', 0)
#                 records.append(value)

#         # Sort by timestamp
#         records.sort(key=lambda x: x['timestamp'])

#         # Get last record
#         last_record = records[-1] if records else None

#         return {
#             "lastRecord": last_record,
#             "allRecords": records,
#             "recordCount": len(records),
#             "averageScores": avg_data or {}
#         }

#     except Exception as e:
#         print(f"[Firebase Error]: {e}")
#         return {
#             "lastRecord": None,
#             "allRecords": [],
#             "recordCount": 0,
#             "averageScores": {},
#             "error": str(e)
#         }


import firebase_admin
from firebase_admin import credentials, db

# Initialize Firebase only once
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'
    })

def get_gait_data(firebase_path="/gaitData"):
    """
    Fetch all gait records AND the average_scores from Firebase.
    """
    try:
        # Fetch entire gaitData node
        ref = db.reference(firebase_path)
        data = ref.get()

        if not data:
            return {
                "lastRecord": None,
                "allRecords": [],
                "recordCount": 0,
                "averageScores": {}
            }

        # Extract average_scores (it's inside gaitData)
        avg_scores = data.get("average_scores", {})

        # Remove average_scores from data to process only records
        records_data = {k: v for k, v in data.items() if k != "average_scores"}

        # Convert dict to list
        records = []
        for key, value in records_data.items():
            if isinstance(value, dict):
                value['recordId'] = key
                value['timestamp'] = value.get('timestamp', 0)
                records.append(value)

        # Sort by timestamp
        records.sort(key=lambda x: x['timestamp'])

        # Get last record
        last_record = records[-1] if records else None

        return {
            "lastRecord": last_record,
            "allRecords": records,
            "recordCount": len(records),
            "averageScores": avg_scores
        }

    except Exception as e:
        print(f"[Firebase Error]: {e}")
        return {
            "lastRecord": None,
            "allRecords": [],
            "recordCount": 0,
            "averageScores": {},
            "error": str(e)
        }