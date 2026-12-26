if __name__ == "__main__":
    from app.loaders.siis_loader import load_siis
    from app.retrieval.semantic_retriever import SemanticRetriever


    # Load SIIS knowledge
    siis = load_siis("data/siis_responses.json")


    # Create retriever
    retriever = SemanticRetriever()


    # Build embeddings for the SIIS knowledge
    retriever.build_index(siis)


    # Test query
    query = "My display has suddenly gone dark and I can't see anything."


    # Search
    results = retriever.search(query, top_k=3)


    print("User query:")
    print(query)

    print("\nTop semantic matches:")

    for rank, (response, score) in enumerate(results, start=1):

        print(f"\n{'=' * 60}")
        print(f"{rank}. {response['siis_response']['title']}")
        print(f"Similarity: {score:.4f}")

        print("\nOriginal query:")
        print(response["original_query"])

        print("\nContent:")
        print(response["siis_response"]["content"])