if __name__ == "__main__":
    from app.loaders.deeplink_loader import load_deeplinks
    from app.retrieval.deeplink_retriever import DeeplinkRetriever


    deeplinks = load_deeplinks("data/deeplinks.json")

    retriever = DeeplinkRetriever()
    retriever.build_index(deeplinks)


    queries = [
        "Configure Touch Sensitivity",
        "Disable Full Screen Gestures",
    ]

    for query in queries:

        print("\n" + "=" * 70)
        print("QUERY:", query)
        print("=" * 70)

        results = retriever.search(query, top_k=10)

        for i, result in enumerate(results, start=1):

            item = result["item"]

            print(f"\n#{i}")
            print("Score:", round(result["score"], 4))
            print("ID:", item.get("id"))
            print("Message:", item.get("message"))
            print("Description:", item.get("description"))
            print("QNA:", item.get("qna_description"))
            print("Deeplink:", item.get("deeplink"))