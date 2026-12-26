if __name__ == "__main__":
    from app.loaders.siis_loader import load_siis
    from app.retrieval.semantic_retriever import SemanticRetriever
    from app.extraction.structure_extractor import extract_plan


    # ---------------------------------------------------------
    # Load SIIS knowledge
    # ---------------------------------------------------------

    siis_responses = load_siis("data/siis_responses.json")


    # ---------------------------------------------------------
    # Build semantic retriever
    # ---------------------------------------------------------

    retriever = SemanticRetriever()

    retriever.build_index(siis_responses)


    # ---------------------------------------------------------
    # Test complaint
    # ---------------------------------------------------------

    query = "My Galaxy S22 screen is completely black and nothing is showing."


    # ---------------------------------------------------------
    # Retrieve relevant SIIS response
    # ---------------------------------------------------------

    results = retriever.search(query, top_k=1)

    siis_response, score = results[0]


    print("\nRetrieved SIIS:")
    print(siis_response["siis_response"]["title"])

    print("\nSimilarity score:")
    print(score)

    print("\n--- SIIS CONTENT SENT TO GEMINI ---")
    print(siis_response["siis_response"]["content"])
    print("-----------------------------------")

    # ---------------------------------------------------------
    # Extract structured troubleshooting plan
    # ---------------------------------------------------------

    plan = extract_plan(
        query,
        siis_response
    )


    # ---------------------------------------------------------
    # Display result
    # ---------------------------------------------------------

    print("\nStructured plan:")
    print(plan.model_dump_json(indent=2))