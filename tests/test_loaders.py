if __name__ == "__main__":
    from app.loaders.siis_loader import load_siis
    from app.loaders.deeplink_loader import load_deeplinks


    siis = load_siis("data/siis_responses.json")
    deeplinks = load_deeplinks("data/deeplinks.json")


    print("SIIS responses:", len(siis))
    print("Deeplinks:", len(deeplinks))

    print("\nFirst SIIS response:")
    print(siis[0])

    print("\nFirst deeplink:")
    print(deeplinks[0])