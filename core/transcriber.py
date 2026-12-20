import os
from functools import lru_cache


@lru_cache(maxsize=1)
def load_model():
    import whisper
    return whisper.load_model(os.getenv("WHISPER_MODEL", "small"))


def transcribe_chunk(chunk_path, language="english"):
    if language not in ("english", "hinglish"):
        raise ValueError("Select English or Hinglish.")
    model = load_model()
    result = model.transcribe(
        str(chunk_path), task="transcribe",
        language="en" if language == "english" else None,
        fp16=str(model.device).startswith("cuda"),
    )
    return result["text"].strip()


def transcribe_all(chunks, language="english"):
    texts = []
    for i, path in enumerate(chunks, 1):
        print(f"Transcribing chunk {i}", flush=True)
        texts.append(transcribe_chunk(path, language))
    return " ".join(texts).strip()
