# EchoNote Gemini update

Back up main.py and core/ first. Merge these files into the existing project. Keep web.py, index.html, utils/audio_processor.py, your other dependencies and your .env file. This is a backend update for the existing app.

In the activated PowerShell environment run

    uv pip install -r requirements-gemini.txt
    python test_offline.py

Set GEMINI_API_KEY in the project .env file. GOOGLE_API_KEY is accepted if the first is empty. Keep APP_PASSWORD and DEMO=0. Existing shell variables take precedence. Keep keys private. For a free-only setup use a project without billing and check the model's quota in Google AI Studio. Google may use free-tier submissions to improve products. Only send permitted content.

    python -m uvicorn web:app --port 8001

Visit http://127.0.0.1:8001 and test with a short clip. FFmpeg, your audio processor dependencies and the earlier YouTube setup are still required. For Docker add -r requirements-gemini.txt to your existing requirements.txt.

Whisper runs locally. Use a multilingual model such as small for Hinglish. Automatic language detection can mix scripts. Notes are in English. MiniLM runs locally on longer transcripts when chat begins and may download weights on first use. English retrieval may be weaker for Hindi. No previous Chroma collection is read or modified. The old load_rag_chain() disk loader is retired. Each active chat uses its own RAM index.

Analysis sends the transcript to Google once (up to 40,000 characters, 1,024 output tokens). The last successful notes stay cached in RAM until replaced or restarted. Chat sends the question and up to three excerpts (320 output tokens). The latest 32 distinct answers are cached per session. No automatic API retries. Limits are per request, not a daily quota. A 429 may require waiting for quota to reset. Offline tests simulate AI and audio and require no key.
