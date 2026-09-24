import time
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SemanticCache:
    def __init__(
        self,
        model_name="all-MiniLM-L6-v2",
        similarity_threshold=0.50
    ):
        self.model = SentenceTransformer(model_name)
        self.similarity_threshold = similarity_threshold
        self.entries = []

    def _embed(self, query):
        return self.model.encode(
            [query],
            convert_to_numpy=True
        )

    def get(self, query):
        if not self.entries:
            return None

        query_embedding = self._embed(query)

        embeddings = [entry["embedding"] for entry in self.entries]

        similarities = cosine_similarity(
            query_embedding,
            embeddings
        )[0]

        best_index = similarities.argmax()
        best_score = float(similarities[best_index])
        print(f"[CACHE] best similarity: {best_score:.4f}")

        if best_score >= self.similarity_threshold:
            entry = self.entries[best_index]

            return {
                "result": entry["result"],
                "similarity": best_score,
                "cache_hit": True
            }

        return None

    def set(self, query, result):
        embedding = self._embed(query)

        self.entries.append({
            "query": query,
            "embedding": embedding[0],
            "result": result,
            "created_at": time.time()
        })

    def clear(self):
        self.entries.clear()

    def size(self):
        return len(self.entries)