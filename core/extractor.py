"""Reuse the combined analysis, including when called by the original CLI."""
from .summarizer import analyze_transcript


def extract_action_items(transcript):
    return analyze_transcript(transcript)["action_items"]


def extract_key_decisions(transcript):
    return analyze_transcript(transcript)["key_decisions"]


def extract_questions(transcript):
    return analyze_transcript(transcript)["open_questions"]
