from ddgs import DDGS

def web_search(query):
    results = []

    with DDGS() as ddgs:
        search_results = ddgs.text(query, max_results=5)

        for r in search_results:
            results.append(r.get("body", ""))

    return "\n".join(results)