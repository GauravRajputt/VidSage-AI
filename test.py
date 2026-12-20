from utils.audio_processor import process_input
from core.transcriber import transcribe_all

source =  "https://youtu.be/8CGOcXDFyls?si=5pM6Fj0dAMu0lwDg"

chunks = process_input(source)

print(transcribe_all(chunks))