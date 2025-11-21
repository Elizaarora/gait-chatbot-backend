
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
#     Fetch all gait records AND the average_scores from Firebase.
#     Records are sorted LEXICOGRAPHICALLY by Firebase key (not by timestamp).
#     Firebase push IDs from ESP32 are chronologically ordered when sorted lexicographically.
#     """
#     try:
#         # Fetch entire gaitData node
#         ref = db.reference(firebase_path)
#         data = ref.get()

#         if not data:
#             return {
#                 "lastRecord": None,
#                 "allRecords": [],
#                 "recordCount": 0,
#                 "averageScores": {}
#             }

#         # Extract average_scores (it's inside gaitData)
#         avg_scores = data.get("average_scores", {})

#         # Remove average_scores from data to process only records
#         records_data = {k: v for k, v in data.items() if k != "average_scores"}

#         # Convert dict to list with recordId
#         records = []
#         for key, value in records_data.items():
#             if isinstance(value, dict):
#                 value['recordId'] = key
#                 value['timestamp'] = value.get('timestamp', 0)
#                 records.append(value)

#         # Sort by Firebase key (lexicographically)
#         # Firebase push IDs are time-ordered when sorted lexicographically
#         records.sort(key=lambda x: x['recordId'])
        
#         # Get last record (last in lexical order = most recent from ESP32)
#         last_record = records[-1] if records else None

#         return {
#             "lastRecord": last_record,
#             "allRecords": records,
#             "recordCount": len(records),
#             "averageScores": avg_scores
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

import os
import json
import firebase_admin
from firebase_admin import credentials, db
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# -----------------------------
# Firebase Initialization (Smart Logic)
# -----------------------------
if not firebase_admin._apps:
    # 1. Try to get credentials from .env (Production/Render)
    cred_env = os.getenv("FIREBASE_CREDENTIALS_JSON")
    
    # 2. Define local path
    local_key_path = "serviceAccountKey.json"

    if cred_env:
        print("✅ [Firebase] Loading credentials from Environment Variable.")
        cred_dict = json.loads(cred_env)
        cred = credentials.Certificate(cred_dict)
    elif os.path.exists(local_key_path):
        print("✅ [Firebase] Loading credentials from local JSON file.")
        cred = credentials.Certificate(local_key_path)
    else:
        # Stop the app if no credentials found
        raise FileNotFoundError(
            "❌ Firebase Credentials not found! "
            "Set FIREBASE_CREDENTIALS_JSON in .env OR ensure serviceAccountKey.json exists."
        )

    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'
    })

def get_gait_data(firebase_path="gaitData"):
    """
    Fetch all gait records AND the average_scores from Firebase.
    Records are sorted LEXICOGRAPHICALLY.
    """
    try:
        ref = db.reference(firebase_path)
        data = ref.get()

        if not data:
            return {
                "lastRecord": None,
                "allRecords": [],
                "recordCount": 0,
                "averageScores": {}
            }

        # Extract average_scores
        avg_scores = data.get("average_scores", {})

        # Remove average_scores from data to process only records
        records_data = {k: v for k, v in data.items() if k != "average_scores"}

        # Convert dict to list with recordId
        records = []
        for key, value in records_data.items():
            if isinstance(value, dict):
                value['recordId'] = key
                value['timestamp'] = value.get('timestamp', 0)
                records.append(value)

        # Sort by Firebase key (lexicographically)
        records.sort(key=lambda x: x['recordId'])
        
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