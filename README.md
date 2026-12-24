# VidSage AI

### Turn videos into knowledge.

VidSage AI is an AI-powered video intelligence platform that
converts YouTube videos and uploaded media into structured,
searchable and interactive knowledge.

It combines speech recognition, generative AI and
Retrieval-Augmented Generation (RAG) to help users
understand and interact with video content.

## Features

- YouTube video analysis
- Local audio and video uploads
- Automatic speech-to-text transcription
- English and Hinglish support
- AI-generated video titles
- Intelligent summarization
- Action item extraction
- Key decision identification
- Unresolved question extraction
- Interactive RAG-based chat
- Downloadable notes
- Responsive web interface

## Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | HTML, CSS, JavaScript |
| Backend | FastAPI |
| Language Model | Gemini Flash-Lite |
| Speech Recognition | OpenAI Whisper |
| Embeddings | Sentence Transformers MiniLM |
| Vector Search | NumPy |
| Audio Processing | FFmpeg |
| YouTube Extraction | yt-dlp |
| Package Manager | uv |
| Containerization | Docker |

## Architecture

```mermaid
flowchart TD
    A[YouTube URL or Media Upload] --> B[Audio Processing]
    B --> C[Whisper Transcription]
    C --> D[Transcript]
    D --> E[Gemini Flash-Lite]
    D --> F[Local Embeddings]
    E --> G[Summary]
    E --> H[Action Items]
    E --> I[Key Decisions]
    E --> J[Open Questions]
    F --> K[Vector Search]
    K --> L[RAG Chat]
    L --> M[Contextual Answers]
```

## Project Structure

```text
VidSage-AI/
├── core/
│   ├── gemini.py
│   ├── transcriber.py
│   ├── summarizer.py
│   ├── extractor.py
│   ├── vector_store.py
│   └── rag_engine.py
├── utils/
│   └── audio_processor.py
├── main.py
├── web.py
├── index.html
├── requirements.txt
├── Dockerfile
└── README.md
```

## Installation

### Prerequisites

- Python 3.12
- uv
- FFmpeg
- Deno
- Google Gemini API key

### Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/VidSage-AI.git
cd VidSage-AI
```

### Create a virtual environment

```bash
uv venv
```

### Install dependencies

```bash
uv pip install -r requirements.txt
```

### Configure environment variables

Create a .env file using .env.example as a template.

Set GEMINI_API_KEY and a strong APP_PASSWORD containing
at least 16 ASCII characters.

### Run the application

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn web:app --port 8001
```

Open http://127.0.0.1:8001

Username: admin

Password: Your configured APP_PASSWORD

## Use Cases

- Meeting intelligence
- Educational video summarization
- Lecture notes generation
- Interview analysis
- Podcast summarization
- Research assistance

## Privacy

Transcription and embeddings run locally on the application server.
Transcript content and relevant excerpts are sent to Gemini
for generation. Only process media you have permission to use.

## Future Improvements

- User authentication and individual accounts
- Persistent chat history
- Timestamp-based answers
- PDF report generation
- Multilingual transcription
- Background processing

