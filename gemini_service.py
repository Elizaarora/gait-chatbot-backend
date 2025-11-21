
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
# # Create Focused Prompt
# # -----------------------------
# def create_prompt(user_question, gait_data):
#     """
#     Create a smart prompt that uses the right data based on the question.
#     """
#     last_record = gait_data.get("lastRecord")
#     avg_scores = gait_data.get("averageScores", {})
#     record_count = gait_data.get("recordCount", 0)
    
#     # Extract average scores - handle both possible key formats
#     avg_gait_score = avg_scores.get("avgGaitScoreLast20") or avg_scores.get("avgGaitScoreLast20", "Not available")
#     avg_classification = avg_scores.get("avgClassificationLast20") or avg_scores.get("avgClassificationLast20", "Not available")
    
#     # Round the score if it exists
#     if isinstance(avg_gait_score, (int, float)):
#         avg_gait_score = round(avg_gait_score, 2)
    
#     if not last_record and not avg_scores:
#         return f"""
# User Question: {user_question}

# Response: No gait data is currently available in the system. Please ensure the gait analysis device is connected and has recorded at least one walking session.
# """
    
#     # Get latest metrics safely
#     equilibrium = last_record.get('equilibriumScore', 'N/A') if last_record else 'N/A'
#     postural_sway = last_record.get('posturalSway', 'N/A') if last_record else 'N/A'
#     walking_speed = last_record.get('walkingSpeed', 'N/A') if last_record else 'N/A'
#     step_width = last_record.get('stepWidth', 'N/A') if last_record else 'N/A'
#     stride_length = last_record.get('strideLength', 'N/A') if last_record else 'N/A'
#     cadence = last_record.get('cadence', 'N/A') if last_record else 'N/A'
#     steps = last_record.get('steps', 'N/A') if last_record else 'N/A'
#     knee_force = last_record.get('kneeForce', 'N/A') if last_record else 'N/A'
    
#     prompt = f"""
# You are a helpful gait analysis assistant. Answer the user's question DIRECTLY and ACCURATELY using the data provided below.

# User Question: {user_question}

# === GAIT SCORE & HEALTH STATUS ===
# Overall Gait Score: {avg_gait_score}
# Health Classification: {avg_classification}
# Total Walking Sessions Recorded: {record_count}
# (Score is averaged from last 20 walking sessions)

# === LATEST WALKING SESSION METRICS ===
# Equilibrium Score: {equilibrium}
# Postural Sway: {postural_sway}
# Walking Speed: {walking_speed} m/s
# Step Width: {step_width}
# Stride Length: {stride_length}
# Cadence: {cadence}
# Steps: {steps}
# Knee Force: {knee_force}

# === HOW TO ANSWER ===
# 1. If user asks "what is my gait score?" or "what's my score?" 
#    → Answer: "Your gait score is {avg_gait_score}"

# 2. If user asks "am I healthy?" or "how is my health?" 
#    → Answer: "Based on your gait analysis, you are {avg_classification}"

# 3. If user asks about specific metrics (walking speed, equilibrium, etc.)
#    → Use the latest session metrics above

# 4. Keep responses 2-4 sentences
# 5. Be encouraging and positive
# 6. Explain what numbers mean in simple terms
# 7. Do NOT provide medical diagnosis
# 8. Do NOT mention how many sessions the score is based on.

# Now answer the question clearly and directly.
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
# Extract Recent Records for Analysis
# -----------------------------
def get_recent_records_summary(all_records, count=10):
    """
    Get the last N records (by lexicographic order) for analysis.
    Returns a clean summary of metrics.
    """
    if not all_records or len(all_records) == 0:
        return "No historical data available"
    
    # Get last N records (already sorted lexicographically in firebase_service)
    recent = all_records[-count:] if len(all_records) >= count else all_records
    
    # Extract key metrics from each record
    metrics_summary = []
    for idx, record in enumerate(recent, 1):
        summary = {
            'reading': idx,
            'steps': record.get('steps', 'N/A'),
            'cadence': record.get('cadence', 'N/A'),
            'walkingSpeed': record.get('walkingSpeed', 'N/A'),
            'strideLength': record.get('strideLength', 'N/A'),
            'stepWidth': record.get('stepWidth', 'N/A'),
            'equilibriumScore': record.get('equilibriumScore', 'N/A'),
            'posturalSway': record.get('posturalSway', 'N/A'),
            'kneeForce': record.get('kneeForce', 'N/A'),
            'frequency': record.get('frequency', 'N/A'),
            'timestamp': record.get('timestamp', 'N/A')
        }
        metrics_summary.append(summary)
    
    return metrics_summary

# -----------------------------
# Create Smart Prompt with Historical Data
# -----------------------------
def create_prompt(user_question, gait_data):
    """
    Create a comprehensive prompt that includes both current and historical data.
    """
    last_record = gait_data.get("lastRecord")
    all_records = gait_data.get("allRecords", [])
    avg_scores = gait_data.get("averageScores", {})
    record_count = gait_data.get("recordCount", 0)
    
    # Extract average scores
    avg_gait_score = avg_scores.get("avgGaitScoreLast20", "Not available")
    avg_classification = avg_scores.get("avgClassificationLast20", "Not available")
    
    # Round the score if it exists
    if isinstance(avg_gait_score, (int, float)):
        avg_gait_score = round(avg_gait_score, 2)
    
    if not last_record and not avg_scores:
        return f"""
User Question: {user_question}

Response: No gait data is currently available in the system. Please ensure the gait analysis device is connected and has recorded at least one walking session.
"""
    
    # Get latest metrics
    equilibrium = last_record.get('equilibriumScore', 'N/A') if last_record else 'N/A'
    postural_sway = last_record.get('posturalSway', 'N/A') if last_record else 'N/A'
    walking_speed = last_record.get('walkingSpeed', 'N/A') if last_record else 'N/A'
    step_width = last_record.get('stepWidth', 'N/A') if last_record else 'N/A'
    stride_length = last_record.get('strideLength', 'N/A') if last_record else 'N/A'
    cadence = last_record.get('cadence', 'N/A') if last_record else 'N/A'
    steps = last_record.get('steps', 'N/A') if last_record else 'N/A'
    knee_force = last_record.get('kneeForce', 'N/A') if last_record else 'N/A'
    frequency = last_record.get('frequency', 'N/A') if last_record else 'N/A'
    
    # Get recent records for historical analysis
    recent_10_records = get_recent_records_summary(all_records, 10)
    recent_20_records = get_recent_records_summary(all_records, 20)
    
    prompt = f"""

YOU MUST NOT answer any question unrelated to gait data, walking metrics, mobility, or the numbers provided. 
If the question is unrelated, REPLY ONLY with:
"I can only answer questions related to your gait or walking metrics."

You are a helpful gait analysis assistant with access to both current and historical data. Answer the user's question DIRECTLY and ACCURATELY.

User Question: {user_question}

=== OVERALL GAIT SCORE & HEALTH STATUS ===
Overall Gait Score (avg of last 20): {avg_gait_score}
Health Classification: {avg_classification}
Total Walking Sessions Recorded: {record_count}

=== LATEST WALKING SESSION (Most Recent by Firebase Key) ===
Steps: {steps}
Cadence: {cadence}
Walking Speed: {walking_speed} m/s
Stride Length: {stride_length}
Step Width: {step_width}
Equilibrium Score: {equilibrium}
Postural Sway: {postural_sway}
Knee Force: {knee_force}
Frequency: {frequency}

=== LAST 10 READINGS (Lexicographically Ordered) ===
{recent_10_records}

=== LAST 20 READINGS (Lexicographically Ordered) ===
{recent_20_records}

=== HOW TO ANSWER ===

1. **Simple Questions:**
   - "What is my gait score?" → Answer: "Your gait score is {avg_gait_score}"
   - "Am I healthy?" → Answer: "Based on your gait analysis, you are {avg_classification}"
   - "How many steps in latest reading?" → Use latest session data

2. **Calculation Questions:**
   - "Average of last 10 step counts" → Calculate from last 10 readings data
   - "Average walking speed of last 5 readings" → Calculate from last 5 readings
   - "Total steps in last 10 sessions" → Sum steps from last 10 readings
   - Show your calculation in a friendly way
   -Example:
   ❌ "Your cadence is 62.09, based on the latest walking session data."
   ✅ "Your cadence is 62.09 steps per minute."

3. **Comparison Questions:**
   - "How does my latest compare to average?" → Compare latest vs historical data
   - "Am I improving?" → Compare recent trends

4. **Guidelines:**
   - Keep responses 2-5 sentences
   - Show calculations when doing averages/totals
   - Be encouraging and positive
   - Explain what numbers mean in simple terms
   - Do NOT provide medical diagnosis
   - Round numbers to 2 decimal places
   - Do NOT mention the total number of sessions unless the user explicitly asks
     (“How many sessions?” or “How many readings do I have?”).


5. **Out Of Scope**
    If the user asks anything NOT related to gait, walking, mobility, health classification, steps, historical gait data, or metrics shown:
    → DO NOT answer the question.
    → Respond with: 
"   I can only answer questions related to your gait or walking metrics. Please ask something about your gait data."

"""
    return prompt

# -----------------------------
# Generate Answer
# -----------------------------
def generate_answer(user_question):
    """
    Fetch real-time Firebase data and generate response using Gemini AI.
    Now supports historical data analysis and calculations.
    """
    try:
        # Get fresh data from Firebase (sorted lexicographically)
        gait_data = get_gait_data()
        
        # Initialize Gemini
        model = init_gemini()
        
        # Create comprehensive prompt with historical data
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