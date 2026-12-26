if __name__ == "__main__":
    from app.loaders.siis_loader import load_siis
    from app.retrieval.siis_retriever import retrieve_siis


    # Load our SIIS knowledge
    siis = load_siis("data/siis_responses.json")


    # Example user complaint
    query = "My display has suddenly gone dark and I can't see anything."


    # Find the most relevant SIIS response
    results = retrieve_siis(query, siis, top_k=3)


    print("User query:")
    print(query)

    print("\nTop SIIS matches:")

    for rank, (response, score) in enumerate(results, start=1):

        print(f"\n{rank}. {response['siis_response']['title']}")
        print(f"   Score: {score}")