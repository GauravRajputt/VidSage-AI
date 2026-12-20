"""Run with python test_offline.py. No downloads or real credentials required."""
import json
import os
import sys
import types
from unittest.mock import Mock, patch

import httpx
import numpy as np
import main
from core import extractor, transcriber, vector_store


def check():
    fake = types.ModuleType("utils.audio_processor")
    fake.process_input = lambda source: ["a", "b"]
    whisper = Mock(device="cpu")
    whisper.transcribe.return_value = {"text": "The release is Friday."}
    notes = dict(title="Release", summary="Friday", action_items="None",
                 key_decisions="Friday", open_questions="None")

    def reply(text):
        return httpx.Response(200, json={"candidates": [
            {"finishReason": "STOP", "content": {"parts": [{"text": text}]}}
        ]})

    with patch.dict(os.environ, GEMINI_API_KEY="fake"), patch.dict(
        sys.modules, {"utils.audio_processor": fake}
    ), patch.object(transcriber, "load_model", return_value=whisper), patch(
        "httpx.post", side_effect=[reply(json.dumps(notes)), reply("Friday"), httpx.Response(429)]
    ) as send:
        result = main.run_pipeline("fake", "hinglish")
        assert whisper.transcribe.call_args.kwargs["language"] is None
        assert whisper.transcribe.call_args.kwargs["task"] == "transcribe"
        assert extractor.extract_key_decisions(result["transcript"]) == "Friday"
        assert send.call_count == 1
        assert "gemini-3.1-flash-lite" in send.call_args.args[0]
        for _ in range(2):
            assert main.ask_question(result["rag_chain"], "When?") == "Friday"
        assert send.call_count == 2
        other = main.build_rag_chain("Different video")
        try:
            main.ask_question(other, "When?")
        except RuntimeError as exc:
            assert "429" in str(exc)
        else:
            raise AssertionError("Missing quota error")
        assert "Friday" not in json.dumps(send.call_args.kwargs["json"])
        try:
            main.analyze_transcript("x"*40001)
        except ValueError:
            pass
        else:
            raise AssertionError("Missing size guard")
        assert send.call_count == 3
        transcriber.transcribe_all(["english"])
        assert whisper.transcribe.call_args.kwargs["language"] == "en"
    with patch.object(vector_store, "get_embeddings") as model:
        index = vector_store.LocalIndex("word " * 340)
        model.return_value.encode.side_effect = [np.eye(4), np.arange(4)]
        assert len(index.search("test")) == 3
    print("Offline checks passed.")


if __name__ == "__main__":
    check()
