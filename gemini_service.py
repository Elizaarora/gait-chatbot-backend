# import google.generativeai as genai
# import os

# def init_gemini():
#     api_key = os.getenv("GEMINI_API_KEY")
#     if not api_key:
#         raise ValueError("GEMINI_API_KEY not set in environment variables")

#     genai.configure(api_key=api_key)
#     model = genai.GenerativeModel("gemini-2.5-flash-lite")
#     return model

# def create_prompt(user_question, data_bundle):
#     last = data_bundle.get("lastRecord")
#     if not last:
#         last = "No gait record available."

#     avg = data_bundle.get("average_scores", {})
#     cls = avg.get("avgClassificationLast20", "N/A")
#     score = avg.get("avgGaitScoreLast20", "N/A")

#     prompt = f"""
# You are a medical-style gait analysis chatbot. 
# Your job is to explain gait metrics in VERY SIMPLE language.

# ### User Question:
# {user_question}

# ### Latest Gait Record:
# {last}

# ### Average of last 20:
# {avg}

# ### Classification:
# {cls}

# ### Gait Score:
# {score}

# ### Your Task:
# - Give a simple doctor-like explanation
# - Compare latest vs average
# - Mention improvements or declines
# - Add 3–5 helpful suggestions
# - Use warm, friendly tone
# - NO medical diagnosis

# ### Respond in this structure:

# 🧍‍♂️ Today's Gait Summary  
# 📊 Key Observations  
# 📈 Trend Check  
# 💡 Helpful Suggestions  
# ℹ️ Medical-style Note
# """
#     return prompt

# def generate_answer(user_question, data_bundle):
#     model = init_gemini()
#     prompt = create_prompt(user_question, data_bundle)
#     response = model.generate_content(prompt)
    
#     # Adjust depending on response structure
#     if hasattr(response, 'text'):
#         return response.text
#     elif hasattr(response, 'output'):
#         # Newer versions may store content differently
#         try:
#             return response.output[0].content[0].text
#         except:
#             return str(response)
#     else:
#         return str(response)






# import os
# import numpy as np
# import google.generativeai as genai
# from firebase_admin import db

# # -----------------------------
# # Gemini AI Initialization
# # -----------------------------
# _model_instance = None  # Singleton to avoid repeated init

# def init_gemini():
#     """
#     Initialize Gemini AI model. Uses singleton pattern to avoid repeated init.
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
#     Fetch the latest gait record from Firebase Realtime Database 
#     and compute average over last 20 records.
#     """
#     ref = db.reference(firebase_path)
#     all_records = ref.get()
#     if not all_records:
#         return {}

#     # Convert Firebase dict to sorted list by timestamp
#     records = sorted(all_records.values(), key=lambda x: x.get("timestamp", 0))
#     last_record = records[-1]

#     # Last 20 records for averaging
#     last20 = records[-20:] if len(records) >= 20 else records
#     gait_scores = [r.get("gaitScore", 0) for r in last20]
#     avg_score = float(np.mean(gait_scores)) if gait_scores else 0.0

#     # Simple classification based on average gait score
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
#     Format a concise prompt for Gemini AI with latest gait info.
#     """
#     last = data_bundle.get("lastRecord", "No gait data available")
#     avg = data_bundle.get("average_scores", {})
#     cls = avg.get("avgClassificationLast20", "N/A")
#     score = avg.get("avgGaitScoreLast20", "N/A")

#     prompt = f"""
# You are a friendly gait analysis assistant. Explain gait metrics in simple, concise, easy-to-understand language.

# ### User Question:
# {user_question}

# ### Latest Gait Record:
# {last}

# ### Average of Last 20 Records:
# {avg}

# ### Classification:
# {cls}

# ### Gait Score:
# {score}

# ### Instructions:
# - Keep answers short and user-friendly
# - Highlight latest vs average briefly
# - Give 1-3 helpful suggestions
# - Use warm, easy-to-read tone
# - Do NOT give medical diagnosis
# """
#     return prompt

# # -----------------------------
# # Generate Answer
# # -----------------------------
# def generate_answer(user_question):
#     """
#     Fetch real-time Firebase data and generate response using Gemini AI.
#     """
#     data_bundle = fetch_latest_gait_data()
#     if not data_bundle:
#         return "No gait data available yet. Please try again later."

#     model = init_gemini()
#     prompt = create_prompt(user_question, data_bundle)

#     # Generate content from Gemini
#     response = model.generate_content(prompt)

#     # Extract text safely
#     if hasattr(response, 'text') and response.text:
#         return response.text
#     elif hasattr(response, 'output'):
#         try:
#             return response.output[0].content[0].text
#         except Exception:
#             return str(response)
#     else:
#         return str(response)



import os
import json
import numpy as np
import google.generativeai as genai
import firebase_admin
from firebase_admin import credentials, db

# -----------------------------
# Firebase Initialization
# -----------------------------
cred_json = os.getenv("FIREBASE_CREDENTIALS_JSON")
if not cred_json:
    raise ValueError("FIREBASE_CREDENTIALS_JSON not set in environment variables")

try:
    cred_dict = json.loads(cred_json)
    cred = credentials.Certificate(cred_dict)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred, {
            'databaseURL': 'https://gaitanalyzer-c23c7-default-rtdb.firebaseio.com'
        })
except Exception as e:
    print(f"[Firebase Init Error]: {e}")
    raise e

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
# Firebase Data Fetching
# -----------------------------
def fetch_latest_gait_data(firebase_path="/gaitData"):
    """
    Fetch latest gait record and compute averages over last 20 records.
    Always returns a dictionary even if no data exists.
    """
    try:
        ref = db.reference(firebase_path)
        all_records = ref.get() or {}
    except Exception as e:
        print(f"[Firebase Error]: {e}")
        return {
            "lastRecord": {},
            "average_scores": {
                "avgGaitScoreLast20": 0.0,
                "avgClassificationLast20": "No Data"
            }
        }

    if not all_records:
        return {
            "lastRecord": {},
            "average_scores": {
                "avgGaitScoreLast20": 0.0,
                "avgClassificationLast20": "No Data"
            }
        }

    records = sorted(all_records.values(), key=lambda x: x.get("timestamp", 0))
    last_record = records[-1]
    last20 = records[-20:] if len(records) >= 20 else records
    gait_scores = [r.get("gaitScore", 0) for r in last20]
    avg_score = float(np.mean(gait_scores)) if gait_scores else 0.0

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
        }
    }

# -----------------------------
# Prompt Creation
# -----------------------------
def create_prompt(user_question, data_bundle):
    """
    Format a concise, precise prompt for Gemini AI.
    """
    last = data_bundle.get("lastRecord", {})
    avg = data_bundle.get("average_scores", {})
    cls = avg.get("avgClassificationLast20", "N/A")
    score = avg.get("avgGaitScoreLast20", "N/A")

    prompt = f"""
You are a friendly gait analysis assistant. Answer the user's question briefly and precisely in 1–3 sentences.
Include only relevant information. Give 1 short tip if appropriate. Do NOT give medical diagnosis.

User Question: {user_question}

Latest Gait Record: {last}
Average of Last 20 Records: {avg}
Classification: {cls}
Gait Score: {score}
"""
    return prompt

# -----------------------------
# Generate Answer
# -----------------------------
def generate_answer(user_question):
    """
    Fetch real-time Firebase data and generate concise response using Gemini AI.
    Always returns a string.
    """
    try:
        data_bundle = fetch_latest_gait_data()
        model = init_gemini()
        prompt = create_prompt(user_question, data_bundle)
        response = model.generate_content(prompt)

        if hasattr(response, 'text') and response.text:
            return response.text.strip()
        elif hasattr(response, 'output'):
            try:
                return response.output[0].content[0].text.strip()
            except Exception:
                return "Sorry, I couldn't process the response."
        else:
            return "Sorry, I couldn't generate a response."
    except Exception as e:
        print(f"[Gemini Error]: {e}")
        return "Sorry, something went wrong while generating the response. Please try again."
