
# import os
# import json
# import numpy as np
# import google.generativeai as genai
# import firebase_admin
# from firebase_admin import credentials, db

# # -----------------------------
# # Firebase Initialization
# # -----------------------------
# cred_json = os.getenv("FIREBASE_CREDENTIALS_JSON")
# if not cred_json:
#     raise ValueError("FIREBASE_CREDENTIALS_JSON not set in environment variables")

# try:
#     cred_dict = json.loads(cred_json)
#     cred = credentials.Certificate(cred_dict)
#     if not firebase_admin._apps:
#         firebase_admin.initialize_app(cred, {
#             'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'
#         })
# except Exception as e:
#     print(f"[Firebase Init Error]: {e}")
#     raise e

# # -----------------------------
# # Gemini AI Initialization (Singleton)
# # -----------------------------
# _model_instance = None

# def init_gemini():
#     """
#     Initialize Gemini AI model once. Uses singleton pattern.
#     """
#     global _model_instance
#     if _model_instance is None:
#         api_key = os.getenv("GEMINI_API_KEY")
#         if not api_key:
#             raise ValueError("GEMINI_API_KEY not set in environment variables")
#         genai.configure(api_key=api_key)
#         _model_instance = genai.GenerativeModel("gemini-2.5-flash-lite")
#     return _model_instance

# # -----------------------------
# # Firebase Data Fetching
# # -----------------------------
# def fetch_latest_gait_data(firebase_path="/gaitData"):
#     """
#     Fetch latest gait record and compute averages over last 20 records.
#     Always returns a dictionary even if no data exists.
#     """
#     try:
#         ref = db.reference(firebase_path)
#         all_records = ref.get() or {}
#     except Exception as e:
#         print(f"[Firebase Error]: {e}")
#         return {
#             "lastRecord": {},
#             "average_scores": {
#                 "avgGaitScoreLast20": 0.0,
#                 "avgClassificationLast20": "No Data"
#             }
#         }

#     if not all_records:
#         return {
#             "lastRecord": {},
#             "average_scores": {
#                 "avgGaitScoreLast20": 0.0,
#                 "avgClassificationLast20": "No Data"
#             }
#         }

#     records = sorted(all_records.values(), key=lambda x: x.get("timestamp", 0))
#     last_record = records[-1]
#     last20 = records[-20:] if len(records) >= 20 else records
#     gait_scores = [r.get("gaitScore", 0) for r in last20]
#     avg_score = float(np.mean(gait_scores)) if gait_scores else 0.0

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
#         }
#     }

# # -----------------------------
# # Prompt Creation
# # -----------------------------
# def create_prompt(user_question, data_bundle):
#     """
#     Format a concise, precise prompt for Gemini AI.
#     """
#     last = data_bundle.get("lastRecord", {})
#     avg = data_bundle.get("average_scores", {})
#     cls = avg.get("avgClassificationLast20", "N/A")
#     score = avg.get("avgGaitScoreLast20", "N/A")

#     prompt = f"""
# You are a friendly gait analysis assistant. Answer the user's question briefly and precisely in 1–3 sentences.
# Include only relevant information. Give 1 short tip if appropriate. Do NOT give medical diagnosis.

# User Question: {user_question}

# Latest Gait Record: {last}
# Average of Last 20 Records: {avg}
# Classification: {cls}
# Gait Score: {score}
# """
#     return prompt

# # -----------------------------
# # Generate Answer
# # -----------------------------
# def generate_answer(user_question):
#     """
#     Fetch real-time Firebase data and generate concise response using Gemini AI.
#     Always returns a string.
#     """
#     try:
#         data_bundle = fetch_latest_gait_data()
#         model = init_gemini()
#         prompt = create_prompt(user_question, data_bundle)
#         response = model.generate_content(prompt)

#         if hasattr(response, 'text') and response.text:
#             return response.text.strip()
#         elif hasattr(response, 'output'):
#             try:
#                 return response.output[0].content[0].text.strip()
#             except Exception:
#                 return "Sorry, I couldn't process the response."
#         else:
#             return "Sorry, I couldn't generate a response."
#     except Exception as e:
#         print(f"[Gemini Error]: {e}")
#         return "Sorry, something went wrong while generating the response. Please try again."


# import os
# import google.generativeai as genai
# from firebase_service import get_gait_data

# # -----------------------------
# # Gemini AI Initialization (Singleton)
# # -----------------------------
# _model_instance = None

# def init_gemini():
#     """
#     Initialize Gemini AI model once. Uses singleton pattern.
#     """
#     global _model_instance
#     if _model_instance is None:
#         api_key = os.getenv("GEMINI_API_KEY")
#         if not api_key:
#             raise ValueError("GEMINI_API_KEY not set in environment variables")
#         genai.configure(api_key=api_key)
#         _model_instance = genai.GenerativeModel("gemini-2.5-flash-lite")
#     return _model_instance

# # -----------------------------
# # Extract Key Metrics
# # -----------------------------
# def extract_key_metrics(record):
#     """
#     Extract only the important gait metrics from a record.
#     """
#     if not record:
#         return "No data available"
    
#     metrics = {}
    
#     # Key gait parameters
#     metric_keys = [
#         'cadence', 'equilibriumScore', 'frequency', 'kneeForce',
#         'posturalSway', 'stepWidth', 'steps', 'strideLength', 
#         'walkingSpeed', 'gaitScore'
#     ]
    
#     for key in metric_keys:
#         if key in record:
#             metrics[key] = round(record[key], 2) if isinstance(record[key], (int, float)) else record[key]
    
#     return metrics

# # -----------------------------
# # Create Smart Prompt
# # -----------------------------
# def create_prompt(user_question, gait_data):
#     """
#     Create a focused prompt for Gemini AI with only relevant data.
#     """
#     last_record = gait_data.get("lastRecord")
#     record_count = gait_data.get("recordCount", 0)
    
#     if not last_record:
#         return f"""
# User Question: {user_question}

# Response: No gait data is currently available in the system. Please ensure the gait analysis device is connected and has recorded at least one walking session.
# """
    
#     # Extract clean metrics
#     metrics = extract_key_metrics(last_record)
    
#     prompt = f"""
# You are a friendly gait analysis assistant. Answer the user's question clearly and concisely.

# User Question: {user_question}

# Latest Gait Metrics:
# {metrics}

# Total Records in Database: {record_count}

# Instructions:
# - Answer directly and naturally
# - Explain metrics in simple terms when asked
# - Keep response to 2-4 sentences
# - Be encouraging and positive
# - Do NOT provide medical diagnosis
# - If asked about specific metrics, focus only on those
# """
#     return prompt

# # -----------------------------
# # Generate Answer
# # -----------------------------
# def generate_answer(user_question):
#     """
#     Fetch real-time Firebase data and generate response using Gemini AI.
#     """
#     try:
#         # Get fresh data from Firebase
#         gait_data = get_gait_data()
        
#         # Initialize Gemini
#         model = init_gemini()
        
#         # Create prompt
#         prompt = create_prompt(user_question, gait_data)
        
#         # Generate response
#         response = model.generate_content(prompt)
        
#         # Extract text
#         if hasattr(response, 'text') and response.text:
#             return response.text.strip()
#         else:
#             return "Sorry, I couldn't generate a response."
            
#     except Exception as e:
#         print(f"[Gemini Error]: {e}")
#         return f"Sorry, something went wrong: {str(e)}"

import os
import google.generativeai as genai
from firebase_service import get_gait_data

# -----------------------------
# Gemini AI Initialization (Singleton)
# -----------------------------
_model_instance = None

def init_gemini():
    """
    Initialize Gemini AI model once. Uses singleton pattern.
    """
    global _model_instance
    if _model_instance is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set in environment variables")
        genai.configure(api_key=api_key)
        _model_instance = genai.GenerativeModel("gemini-2.5-flash-lite")
    return _model_instance

# -----------------------------
# Create Focused Prompt
# -----------------------------
def create_prompt(user_question, gait_data):
    """
    Create a smart prompt that uses the right data based on the question.
    """
    last_record = gait_data.get("lastRecord")
    avg_scores = gait_data.get("averageScores", {})
    record_count = gait_data.get("recordCount", 0)
    
    # Extract average scores - handle both possible key formats
    avg_gait_score = avg_scores.get("avgGaitScoreLast20") or avg_scores.get("avgGaitScoreLast20", "Not available")
    avg_classification = avg_scores.get("avgClassificationLast20") or avg_scores.get("avgClassificationLast20", "Not available")
    
    # Round the score if it exists
    if isinstance(avg_gait_score, (int, float)):
        avg_gait_score = round(avg_gait_score, 2)
    
    if not last_record and not avg_scores:
        return f"""
User Question: {user_question}

Response: No gait data is currently available in the system. Please ensure the gait analysis device is connected and has recorded at least one walking session.
"""
    
    # Get latest metrics safely
    equilibrium = last_record.get('equilibriumScore', 'N/A') if last_record else 'N/A'
    postural_sway = last_record.get('posturalSway', 'N/A') if last_record else 'N/A'
    walking_speed = last_record.get('walkingSpeed', 'N/A') if last_record else 'N/A'
    step_width = last_record.get('stepWidth', 'N/A') if last_record else 'N/A'
    stride_length = last_record.get('strideLength', 'N/A') if last_record else 'N/A'
    cadence = last_record.get('cadence', 'N/A') if last_record else 'N/A'
    steps = last_record.get('steps', 'N/A') if last_record else 'N/A'
    knee_force = last_record.get('kneeForce', 'N/A') if last_record else 'N/A'
    
    prompt = f"""
You are a helpful gait analysis assistant. Answer the user's question DIRECTLY and ACCURATELY using the data provided below.

User Question: {user_question}

=== GAIT SCORE & HEALTH STATUS ===
Overall Gait Score: {avg_gait_score}
Health Classification: {avg_classification}
Total Walking Sessions Recorded: {record_count}
(Score is averaged from last 20 walking sessions)

=== LATEST WALKING SESSION METRICS ===
Equilibrium Score: {equilibrium}
Postural Sway: {postural_sway}
Walking Speed: {walking_speed} m/s
Step Width: {step_width}
Stride Length: {stride_length}
Cadence: {cadence}
Steps: {steps}
Knee Force: {knee_force}

=== HOW TO ANSWER ===
1. If user asks "what is my gait score?" or "what's my score?" 
   → Answer: "Your gait score is {avg_gait_score}"

2. If user asks "am I healthy?" or "how is my health?" 
   → Answer: "Based on your gait analysis, you are {avg_classification}"

3. If user asks about specific metrics (walking speed, equilibrium, etc.)
   → Use the latest session metrics above

4. Keep responses 2-4 sentences
5. Be encouraging and positive
6. Explain what numbers mean in simple terms
7. Do NOT provide medical diagnosis
8. Do NOT mention how many sessions the score is based on.

Now answer the question clearly and directly.
"""
    return prompt

# -----------------------------
# Generate Answer
# -----------------------------
def generate_answer(user_question):
    """
    Fetch real-time Firebase data and generate response using Gemini AI.
    """
    try:
        # Get fresh data from Firebase
        gait_data = get_gait_data()
        
        # Initialize Gemini
        model = init_gemini()
        
        # Create prompt
        prompt = create_prompt(user_question, gait_data)
        
        # Generate response
        response = model.generate_content(prompt)
        
        # Extract text
        if hasattr(response, 'text') and response.text:
            return response.text.strip()
        else:
            return "Sorry, I couldn't generate a response."
            
    except Exception as e:
        print(f"[Gemini Error]: {e}")
        return f"Sorry, something went wrong: {str(e)}"