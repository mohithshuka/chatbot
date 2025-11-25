# backend_gemini.py
import os
import uuid
from typing import Dict
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
import google.generativeai as genai

API_KEY = os.environ.get("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("Set environment variable GOOGLE_API_KEY before running backend.")

genai.configure(api_key=API_KEY)

MODEL_NAME = "gemini-2.5-flash"  # adjust as needed

app = FastAPI(title="Gemini Chat Backend (session-based)")

# In-memory store: session_id -> chat object
sessions: Dict[str, object] = {}

class CreateSessionResponse(BaseModel):
    session_id: str

class SendRequest(BaseModel):
    session_id: str
    message: str

class SendResponse(BaseModel):
    reply: str
    model_version: str = None

@app.post("/sessions/create", response_model=CreateSessionResponse)
def create_session():
    model = genai.GenerativeModel(MODEL_NAME)
    chat = model.start_chat()
    session_id = str(uuid.uuid4())
    sessions[session_id] = chat
    return CreateSessionResponse(session_id=session_id)

@app.post("/sessions/send", response_model=SendResponse)
def send_message(req: SendRequest):
    session_id = req.session_id
    msg = req.message
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    chat = sessions[session_id]
    try:
        response = chat.send_message(msg)
        # response.text is the usual way; fallback to convert object to string
        reply = response.text if hasattr(response, "text") else str(response)
        model_ver = getattr(response, "model_version", None)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"API error: {e}")

    return SendResponse(reply=reply, model_version=model_ver)

@app.post("/sessions/end")
def end_session(session_id: str = Body(..., embed=True)):
    if session_id in sessions:
        del sessions[session_id]
        return {"status": "ended", "session_id": session_id}
    raise HTTPException(status_code=404, detail="Session not found")
