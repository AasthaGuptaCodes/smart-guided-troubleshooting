import re


def tokenize(text):
    """
    Convert text into a set of lowercase words.
    """
    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())
    return set(words)


def similarity(query, text):
    """
    Calculate simple word-overlap similarity
    between the user's query and a piece of text.
    """
    query_words = tokenize(query)
    text_words = tokenize(text)

    if not query_words or not text_words:
        return 0.0

    common_words = query_words.intersection(text_words)

    return len(common_words) / len(query_words)


def retrieve_siis(query, siis_responses, top_k=3):
    """
    Find the top-k SIIS responses that are most relevant
    to the user's query.
    """

    results = []

    for response in siis_responses:

        original_query = response["original_query"]
        title = response["siis_response"]["title"]
        content = response["siis_response"]["content"]

        query_score = similarity(query, original_query)
        title_score = similarity(query, title)
        content_score = similarity(query, content)

        score = (
            0.5 * query_score
            + 0.3 * title_score
            + 0.2 * content_score
        )

        results.append((response, score))

    # Highest score first
    results.sort(key=lambda x: x[1], reverse=True)

    return results[:top_k]