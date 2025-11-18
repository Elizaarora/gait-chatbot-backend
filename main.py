# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from models import ChatRequest
# from firebase_service import get_gait_data
# from gemini_service import generate_answer

# app = FastAPI(title="Gait Analyzer Chatbot API")

# from dotenv import load_dotenv
# import os

# load_dotenv()  # loads .env variables

# print(os.getenv("GEMINI_API_KEY"))  # optional check


# # Allow frontend apps to call this API
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],   # you can restrict later
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.get("/")
# def root():
#     return {"message": "Gait Analyzer Chatbot Backend is running."}

# @app.post("/chat")
# def chat_endpoint(req: ChatRequest):
#     # 1. Fetch realtime gait data from Firebase
#     data_bundle = get_gait_data()

#     if data_bundle is None:
#         return {"answer": "No gait data found in Firebase yet."}

#     # 2. Ask Gemini to generate response
#     answer = generate_answer(req.question, data_bundle)

#     # 3. Return result to frontend
#     return {
#         "answer": answer,
#         "metadata": data_bundle
#     }

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import ChatRequest
from gemini_service import generate_answer
from firebase_service import get_gait_data  # import our Firebase helper

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Optional: check GEMINI_API_KEY
print("GEMINI_API_KEY:", os.getenv("GEMINI_API_KEY"))

# -------------------
# Initialize FastAPI
# -------------------
app = FastAPI(title="Gait Analyzer Chatbot API")

# CORS settings (allow frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------
# Health check
# -------------------
@app.get("/")
def root():
    return {"message": "Gait Analyzer Chatbot Backend is running."}

# -------------------
# Chat endpoint
# -------------------
@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    """
    Receives a question from frontend, fetches live Firebase gait data,
    and returns a response from Gemini AI.
    """
    # 1. Fetch realtime gait data from Firebase
    data_bundle = get_gait_data()

    if not data_bundle:
        return {"answer": "No gait data found in Firebase yet."}

    # 2. Call Gemini AI with question + live data
    answer = generate_answer(req.question)

    # 3. Return response
    return {
        "answer": answer,
        "metadata": data_bundle  # optional: useful for frontend
    } 
