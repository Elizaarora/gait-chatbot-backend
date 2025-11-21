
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

#         # Convert dict to list
#         records = []
#         for key, value in records_data.items():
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
#     Uses Firebase key order (insertion order) instead of timestamp sorting.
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
        
#         # Get last record (last in lexical order)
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
    Records are sorted LEXICOGRAPHICALLY by Firebase key (not by timestamp).
    Firebase push IDs from ESP32 are chronologically ordered when sorted lexicographically.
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

        # Convert dict to list with recordId
        records = []
        for key, value in records_data.items():
            if isinstance(value, dict):
                value['recordId'] = key
                value['timestamp'] = value.get('timestamp', 0)
                records.append(value)

        # Sort by Firebase key (lexicographically)
        # Firebase push IDs are time-ordered when sorted lexicographically
        records.sort(key=lambda x: x['recordId'])
        
        # Get last record (last in lexical order = most recent from ESP32)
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