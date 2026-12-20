import os
import re
import secrets
import tempfile
import time
import traceback

from pathlib import Path
from threading import Lock
from urllib.parse import urlsplit, parse_qs

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    HTTPException,
    Form,
    UploadFile,
    Depends,
    Request
)

from fastapi.responses import FileResponse, Response
from fastapi.security import HTTPBasic, HTTPBasicCredentials


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

demo = os.getenv("DEMO", "0") == "1"
password = os.getenv("APP_PASSWORD", "")


# ==========================================
# IMPORT AI PIPELINE
# ==========================================

if not demo:

    if len(password) < 16 or not password.isascii():
        raise RuntimeError(
            "APP_PASSWORD must contain at least 16 ASCII characters."
        )

    from main import run_pipeline, ask_question


# ==========================================
# AUTHENTICATION
# ==========================================

security = HTTPBasic(auto_error=False)


def authorize(
    credentials: HTTPBasicCredentials | None = Depends(security)
):
    if demo:
        return

    if (
        not credentials
        or credentials.username != "admin"
        or not secrets.compare_digest(
            credentials.password, password
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Basic"}
        )


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="VidSage AI - Video Intelligence Platform",
    version="1.0.0",
    dependencies=[Depends(authorize)],
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

lock = Lock()
sessions = {}


# ==========================================
# SECURITY MIDDLEWARE
# ==========================================

@app.middleware("http")
async def headers(request: Request, call_next):

    if request.method == "POST":
        if request.headers.get("x-echonote") != "1":
            return Response(status_code=403)

    response = await call_next(request)

    response.headers.update({
        "Cache-Control": "no-store",
        "X-Frame-Options": "DENY",
        "X-Content-Type-Options": "nosniff"
    })

    return response


# ==========================================
# FRONTEND - DISPLAY INDEX.HTML
# ==========================================

@app.get("/")
def home():

    html_file = BASE_DIR / "index.html"

    if not html_file.is_file():
        raise HTTPException(
            status_code=404,
            detail="index.html is missing. Place it beside web.py."
        )

    return FileResponse(
        path=html_file,
        media_type="text/html"
    )


# ==========================================
# APPLICATION MODE
# ==========================================

@app.get("/mode")
def mode():
    return {
        "demo": demo
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "message": "AI Video Assistant API is running"
    }


# ==========================================
# YOUTUBE URL VALIDATION
# ==========================================

def youtube(url: str):

    try:
        u = urlsplit(url.strip())
        host = u.hostname

        allowed_hosts = (
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be"
        )

        if (
            u.scheme in ("http", "https")
            and host in allowed_hosts
        ):

            if host == "youtu.be":
                video = u.path.strip("/")

            elif u.path == "/watch":
                video = parse_qs(
                    u.query
                ).get("v", [""])[0]

            else:
                video = re.sub(
                    r"^/(shorts|live|embed)/",
                    "",
                    u.path
                )

            if re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
                return (
                    "https://www.youtube.com/watch?v="
                    + video
                )

    except ValueError:
        pass

    raise HTTPException(
        status_code=400,
        detail="Please enter a valid YouTube video URL."
    )


# ==========================================
# REMOVE EXPIRED CHAT SESSIONS
# ==========================================

def prune():

    for key, (expiry, _) in list(sessions.items()):

        if expiry <= time.monotonic():
            del sessions[key]


# ==========================================
# ANALYZE VIDEO
# ==========================================

@app.post("/analyze")
def analyze(
    language: str = Form(...),
    url: str = Form(""),
    file: UploadFile | None = None
):

    if demo:
        raise HTTPException(
            status_code=403,
            detail="Application is running in demo mode."
        )

    if language not in ("english", "hinglish"):
        raise HTTPException(
            status_code=400,
            detail="Choose English or Hinglish."
        )

    if not lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Another video is being processed. Please wait."
        )

    try:

        prune()

        with tempfile.TemporaryDirectory() as folder:

            # Process uploaded files

            if file and file.filename:

                ext = Path(file.filename).suffix.lower()

                allowed_extensions = {
                    ".mp4",
                    ".mp3",
                    ".wav",
                    ".m4a",
                    ".webm",
                    ".mov"
                }

                if ext not in allowed_extensions:
                    raise HTTPException(
                        status_code=400,
                        detail="Unsupported file format."
                    )

                if not file.size or file.size > 100 * 1024**2:
                    raise HTTPException(
                        status_code=400,
                        detail="File must be nonempty and under 100 MB."
                    )

                path = Path(folder) / ("input" + ext)

                with path.open("wb") as out:

                    while block := file.file.read(1024**2):
                        out.write(block)

                source = str(path)

            # Process YouTube URL

            elif url.strip():

                source = youtube(url)

            else:

                raise HTTPException(
                    status_code=400,
                    detail="Provide a YouTube URL or upload a file."
                )

            print("Starting AI Video Assistant...", flush=True)
            print(f"Language: {language}", flush=True)

            # Call your existing AI pipeline

            result = dict(
                run_pipeline(source, language)
            )

            print("Video analysis completed.", flush=True)

            # Store RAG chain on the server

            token = secrets.token_urlsafe(32)

            rag_chain = result.pop("rag_chain")

            sessions[token] = (
                time.monotonic() + 3600,
                rag_chain
            )

            # Keep the latest five sessions

            if len(sessions) > 5:
                del sessions[next(iter(sessions))]

            result["token"] = token

            return result

    except HTTPException:
        raise

    except Exception:

        print("ERROR DURING VIDEO ANALYSIS:", flush=True)
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=(
                "Video analysis failed. "
                "Check your terminal for the error."
            )
        )

    finally:
        lock.release()


# ==========================================
# CHAT WITH VIDEO
# ==========================================

@app.post("/ask")
def ask(
    token: str = Form(...),
    question: str = Form(..., max_length=2000)
):

    question = question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    with lock:

        prune()

        if token not in sessions:
            raise HTTPException(
                status_code=410,
                detail="Session expired. Analyze the video again."
            )

        try:

            rag_chain = sessions[token][1]

            answer = ask_question(
                rag_chain,
                question
            )

            return {
                "answer": str(
                    getattr(answer, "content", answer)
                )
            }

        except Exception:

            print("ERROR DURING CHAT:", flush=True)
            traceback.print_exc()

            raise HTTPException(
                status_code=500,
                detail="Unable to generate an answer."
            )