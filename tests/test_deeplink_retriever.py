if __name__ == "__main__":
    from app.loaders.deeplink_loader import load_deeplinks
    from app.retrieval.deeplink_retriever import DeeplinkRetriever

    def detect_polarity(text):
        text = text.lower()

        enable_words = [
            "enable",
            "turn on",
            "switch on",
            "increase",
            "activate",
            "use",
        ]

        disable_words = [
            "disable",
            "turn off",
            "switch off",
            "decrease",
            "deactivate",
            "stop using",
        ]

        for word in enable_words:
            if word in text:
                return "enable"

        for word in disable_words:
            if word in text:
                return "disable"

        return None

    deeplinks = load_deeplinks(
        "data/deeplinks.json"
    )

    print(f"Loaded deeplinks: {len(deeplinks)}")


    retriever = DeeplinkRetriever()

    print("Building deeplink index...")

    retriever.build_index(deeplinks)

    print("Index built.")


    queries = [
        "Open Wi-Fi settings",
        "Charge the device"
    ]


    for query in queries:

        print("\n" + "=" * 70)
        print(f"QUERY: {query}")
        print("=" * 70)

        results = retriever.search(
            query,
            top_k=5
        )

        for i, result in enumerate(results, start=1):

            item = result["item"]

            print(f"\n{i}. Combined score: {result['score']:.4f}")

            print(
                f"   Description score: "
                f"{result['description_score']:.4f}"
            )

            print(
                f"   Q&A score: "
                f"{result['qna_score']:.4f}"
            )

            print(
                f"   Message score: "
                f"{result['message_score']:.4f}"
            )

            print(
                f"   Description: "
                f"{item.get('description')}"
            )

            print(
                f"   Message: "
                f"{item.get('message')}"
            )

            print(
                f"   Deeplink: "
                f"{item.get('deeplink')}"
            )

        print("\n" + "=" * 70)
    print("RESOLUTION TEST")
    print("=" * 70)

    test_queries = [
        "Open Wi-Fi settings",
        "Charge the device",
    ]

    for query in test_queries:

        result = retriever.resolve(query)

        print(f"\nQuery: {query}")

        if result is None:
            print("Resolved deeplink: None")
        else:
            print(
                "Resolved deeplink:",
                result["deeplink"]
            )

            print(
                "Description:",
                result["description"]
            )

    tests = [
        "Enable Touch sensitivity",
        "Disable Touch sensitivity",
        "Open Wi-Fi settings",
        "Charge the device",
    ]

    for query in tests:
        result = retriever.resolve(query)

        print("\nQUERY:", query)

        if result:
            print("MATCH:", result["message"])
            print("URI:", result["deeplink"])
        else:
            print("MATCH: None")