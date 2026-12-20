from core.gemini import api_key
from core.rag_engine import ask_question, build_rag_chain
from core.summarizer import analyze_transcript
from core.transcriber import transcribe_all


def run_pipeline(source: str, language: str = "english") -> dict:
    api_key()
    from utils.audio_processor import process_input

    chunks = process_input(source)
    transcript = transcribe_all(chunks, language.strip().lower())
    notes = analyze_transcript(transcript)
    return {
        **notes,
        "transcript": transcript,
        "rag_chain": build_rag_chain(transcript),
    }


if __name__ == "__main__":
    # CLI entry point
    source = input("Enter YouTube URL or local file path: ").strip()
    language = input("Language (english/hinglish): ").strip() or "english"
    result = run_pipeline(source, language)

    print("\n" + "=" * 60)
    print(f"📌 Title: {result['title']}")
    print(f"\n📋 Summary:\n{result['summary']}")
    print(f"\n✅ Action Items:\n{result['action_items']}")
    print(f"\n🔑 Key Decisions:\n{result['key_decisions']}")
    print(f"\n❓ Open Questions:\n{result['open_questions']}")
    print("=" * 60)

    # Phase 2 — Chat with your meeting via RAG
    print("\n💬 Chat with your meeting (type 'exit' to quit)\n")
    rag_chain = result["rag_chain"]
    while True:
        question = input("You: ").strip()
        if question.lower() in ["exit", "quit", "q"]:
            print("👋 Goodbye!")
            break
        if not question:
            continue
        answer = ask_question(rag_chain, question)
        print(f"\n🤖 Assistant: {answer}\n")