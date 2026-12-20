
import os
import uuid
import shutil
import tempfile

from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import your existing AI pipeline
from main import run_pipeline
from core.rag_engine import ask_question


app = FastAPI(
    title="AI Video Assistant",
    description="AI-powered video intelligence API",
    version="1.0.0"
)


# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Temporary session storage
rag_sessions = {}


class ChatRequest(BaseModel):
    session_id: str
    question: str


@app.get("/")
def home():
    return {
        "message": "AI Video Assistant API is running"
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}


# ----------------------------------
# VIDEO ANALYSIS USING URL OR PATH
# ----------------------------------

@app.post("/api/analyze")
def analyze_video(
    source: str = Form(...),
    language: str = Form("english")
):

    try:
        result = run_pipeline(source, language)

        session_id = str(uuid.uuid4())

        rag_sessions[session_id] = result["rag_chain"]

        return {
            "session_id": session_id,
            "title": result["title"],
            "transcript": result["transcript"],
            "summary": result["summary"],
            "action_items": result["action_items"],
            "key_decisions": result["key_decisions"],
            "open_questions": result["open_questions"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ----------------------------------
# LOCAL MEDIA UPLOAD
# ----------------------------------

@app.post("/api/analyze-upload")
def analyze_upload(
    file: UploadFile = File(...),
    language: str = Form("english")
):

    allowed_extensions = {
        ".mp4", ".mp3", ".wav", ".m4a",
        ".mov", ".mkv", ".webm", ".mpeg"
    }

    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported media file format."
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name

        result = run_pipeline(temp_path, language)

        session_id = str(uuid.uuid4())

        rag_sessions[session_id] = result["rag_chain"]

        return {
            "session_id": session_id,
            "title": result["title"],
            "transcript": result["transcript"],
            "summary": result["summary"],
            "action_items": result["action_items"],
            "key_decisions": result["key_decisions"],
            "open_questions": result["open_questions"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        file.file.close()

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# ----------------------------------
# CHAT WITH VIDEO USING RAG
# ----------------------------------

@app.post("/api/chat")
def chat(request: ChatRequest):

    rag_chain = rag_sessions.get(request.session_id)

    if rag_chain is None:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found."
        )

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        answer = ask_question(
            rag_chain,
            request.question
        )

        return {
            "answer": str(answer)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
