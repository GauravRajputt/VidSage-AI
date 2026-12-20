"""Index each transcript separately in RAM. Embed locally on first question."""
from functools import lru_cache


@lru_cache(maxsize=1)
def get_embeddings():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")


class LocalIndex:
    def __init__(self, transcript):
        words = transcript.split()
        if not words:
            raise ValueError("Empty transcript")
        self.chunks = []
        for start in range(0, len(words), 80):
            self.chunks.append(" ".join(words[start:start+100]))
            if start + 100 >= len(words):
                break
        self.vectors = None

    def search(self, question, k=3):
        if len(self.chunks) <= k:
            return self.chunks
        model = get_embeddings()
        if self.vectors is None:
            self.vectors = model.encode(self.chunks, normalize_embeddings=True)
        query = model.encode(question, normalize_embeddings=True)
        scores = self.vectors @ query
        return [self.chunks[i] for i in sorted(scores.argsort()[-k:])]


def build_vector_store(transcript):
    return LocalIndex(transcript)


def get_retriever(vector_store, k=3):
    return lambda question: vector_store.search(question, k)
