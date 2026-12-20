import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "schemes.json"

if not DATA_PATH.is_file():
    DATA_PATH = BASE_DIR / "schemes.json"

with DATA_PATH.open("r", encoding="utf-8") as file:
    SCHEMES = json.load(file)

if not isinstance(SCHEMES, list):
    raise ValueError("schemes.json must contain a list")

print(f"RAG: {len(SCHEMES)} schemes loaded", flush=True)

NO_MATCH = "No relevant government scheme found."


def normalize(text):
    return " ".join(str(text).casefold().split())


def search_schemes(query, top_k=3):
    query = normalize(query)
    results = []

    for scheme in SCHEMES:
        score = 0

        name = normalize(scheme.get("name", ""))
        hindi_name = normalize(scheme.get("name_hindi", ""))

        if name and name in query:
            score += 10

        if hindi_name and hindi_name in query:
            score += 10

        for keyword in scheme.get("keywords", []):
            keyword = normalize(keyword)

            if keyword and re.search(
                r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
                query
            ):
                score += 3

        if score > 0:
            results.append((score, scheme))

    results.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        scheme
        for score, scheme in results[:top_k]
    ]


def get_context(query):
    schemes = search_schemes(query)

    if not schemes:
        return NO_MATCH

    return json.dumps(
        schemes,
        ensure_ascii=False,
        indent=2
    )


if __name__ == "__main__":
    query = input("Ask about a scheme: ")
    print(get_context(query))