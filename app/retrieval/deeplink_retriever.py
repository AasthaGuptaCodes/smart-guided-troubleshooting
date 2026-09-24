from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

def detect_polarity(text):
    text = text.lower()

    enable_phrases = [
        "enable",
        "turn on",
        "switch on",
        "activate",
        "increase",
        "allow"
    ]

    disable_phrases = [
        "disable",
        "turn off",
        "switch off",
        "deactivate",
        "decrease",
        "stop"
    ]

    for phrase in disable_phrases:
        if phrase in text:
            return "disable"

    for phrase in enable_phrases:
        if phrase in text:
            return "enable"

    return None


class DeeplinkRetriever:

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.deeplinks = []

        self.description_embeddings = None
        self.qna_embeddings = None
        self.message_embeddings = None

    def build_index(self, deeplinks):
        self.deeplinks = deeplinks

        descriptions = []
        qna_descriptions = []
        messages = []

        for item in deeplinks:
            descriptions.append(
                item.get("description", "")
            )

            qna_descriptions.append(
                item.get("qna_description", "")
            )

            messages.append(
                item.get("message", "")
            )

        self.description_embeddings = self.model.encode(
            descriptions,
            convert_to_numpy=True
        )

        self.qna_embeddings = self.model.encode(
            qna_descriptions,
            convert_to_numpy=True
        )

        self.message_embeddings = self.model.encode(
            messages,
            convert_to_numpy=True
        )

    def search(self, query, top_k=5):

        if self.description_embeddings is None:
            raise ValueError(
                "Deeplink index has not been built."
            )

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True
        )

        description_scores = cosine_similarity(
            query_embedding,
            self.description_embeddings
        )[0]

        qna_scores = cosine_similarity(
            query_embedding,
            self.qna_embeddings
        )[0]

        message_scores = cosine_similarity(
            query_embedding,
            self.message_embeddings
        )[0]

        # Weighted score
        #
        # Description is the strongest signal because
        # it describes exactly what screen the deeplink opens.
        #
        # Q&A description gives semantic context.
        #
        # Message is useful, but can be generic.

        combined_scores = (
            0.60 * description_scores
            + 0.30 * qna_scores
            + 0.10 * message_scores
        )

        ranked_indices = combined_scores.argsort()[::-1][:top_k]

        results = []

        for index in ranked_indices:

            item = self.deeplinks[index]

            results.append({
                "item": item,
                "score": float(combined_scores[index]),
                "description_score": float(
                    description_scores[index]
                ),
                "qna_score": float(
                    qna_scores[index]
                ),
                "message_score": float(
                    message_scores[index]
                )
            })

        return results

    def resolve(self, action_name, description="", steps=None, top_k=10):
        steps = steps or []

        query_parts = [action_name, description, *steps]
        query = ". ".join(part for part in query_parts if part)

        candidates = self.search(query, top_k=top_k)

        if not candidates:
            return None

        requested_polarity = detect_polarity(query)

        filtered_candidates = []

        for candidate in candidates:
            item = candidate["item"]

            catalog_text = " ".join([
                item.get("message", ""),
                item.get("description", ""),
                item.get("qna_description", "")
            ])

            catalog_polarity = detect_polarity(catalog_text)

            if requested_polarity == "enable":
                if catalog_polarity == "disable":
                    continue

            elif requested_polarity == "disable":
                if catalog_polarity == "enable":
                    continue

            filtered_candidates.append(candidate)

        if not filtered_candidates:
            return None

        best = filtered_candidates[0]

        if best["score"] < 0.65:
            return None

        return best["item"]