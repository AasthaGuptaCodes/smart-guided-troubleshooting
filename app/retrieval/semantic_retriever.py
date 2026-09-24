from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SemanticRetriever:

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.responses = []
        self.embeddings = None

    def build_index(self, siis_responses):
        """
        Create embeddings for all SIIS responses.
        """

        self.responses = siis_responses

        texts = []

        for response in siis_responses:
            original_query = response["original_query"]
            title = response["siis_response"]["title"]

            # Combine the most useful semantic information
            text = f"{original_query}. {title}"

            texts.append(text)

        self.embeddings = self.model.encode(
            texts,
            convert_to_numpy=True
        )

    def search(self, query, top_k=3):
        """
        Find the most semantically similar SIIS responses.
        """

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True
        )

        similarities = cosine_similarity(
            query_embedding,
            self.embeddings
        )[0]

        ranked_indices = similarities.argsort()[::-1][:top_k]

        results = []

        for index in ranked_indices:
            results.append(
                (
                    self.responses[index],
                    float(similarities[index])
                )
            )

        return results