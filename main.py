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
from dotenv import load_dotenv
import os
from gemini_service import generate_answer
from firebase_service import get_gait_data

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(title="Gait Analyzer Chatbot API")

# CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------
# Health Check
# -------------------
@app.get("/")
def root():
    return {
        "message": "Gait Analyzer Chatbot Backend is running.",
        "status": "healthy",
        "endpoints": {
            "chat": "/chat",
            "data": "/data"
        }
    }

# -------------------
# Get Raw Gait Data
# -------------------
@app.get("/data")
def get_data():
    """
    Endpoint to fetch raw gait data from Firebase.
    Useful for debugging or direct data access.
    """
    data = get_gait_data()
    return data

# -------------------
# Chat Endpoint
# -------------------
@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    """
    Main chat endpoint.
    Receives a question, fetches live Firebase data, and returns AI response.
    """
    if not req.question or req.question.strip() == "":
        return {
            "answer": "Please ask a question about your gait analysis.",
            "error": "Empty question"
        }
    
    # Generate AI answer (it fetches Firebase data internally)
    answer = generate_answer(req.question)
    
    # Return clean response
    return {
        "answer": answer
    }