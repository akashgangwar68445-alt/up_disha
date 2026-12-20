import json
import unicodedata

from pathlib import Path
from difflib import SequenceMatcher
from collections import Counter
from indic_nlp import analyze_query


# ============== DATASET PATH ==============

DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "schemes.json"
)

NO_MATCH = "No relevant scheme found."


# ============== TEXT NORMALIZATION ==============

def normalize(text):

    text = unicodedata.normalize(
        "NFKC", str(text or "")
    ).casefold()

    return " ".join("".join(

        ch if (
            ch.isalnum()
            or unicodedata.category(ch).startswith("M")
        )
        else " "

        for ch in text

    ).split())


# ============== COMMON WORDS ==============

STOP = set(normalize(

    "what is are the a an of for to in and or me my "
    "can i get how tell about please scheme schemes "
    "yojana pm pradhan mantri government documents "
    "required eligibility benefits apply "
    "kya hai ka ki ke ko se me mein batao yojna "
    "क्या है हैं का की के को से में और मुझे बताओ "
    "योजना योजनाएं प्रधानमंत्री प्रधान मंत्री "
    "दस्तावेज पात्रता लाभ आवेदन"

).split())


def tokens(text):

    return [
        word for word in normalize(text).split()
        if word not in STOP
    ]


# ============== LOAD ALL SCHEMES ==============

def load_schemes():

    with DATA_PATH.open(
        encoding="utf-8-sig"
    ) as file:

        data = json.load(file)

    if isinstance(data, dict):
        data = data.get("schemes")

    if not isinstance(data, list):
        raise ValueError(
            "Invalid schemes.json format"
        )

    return [
        scheme for scheme in data
        if isinstance(scheme, dict)
        and scheme.get("name")
    ]


SCHEMES = load_schemes()

print("RAG:", len(SCHEMES), "schemes loaded")


# ============== KEYWORD EXTRACTION ==============

def keyword_list(scheme):

    values = []

    fields = (
        "keywords",
        "aliases",
        "keywords_hindi",
        "aliases_hindi"
    )

    for field in fields:

        value = scheme.get(field, [])

        if isinstance(value, str):

            values.append(value)

        elif isinstance(value, list):

            values.extend(
                str(item) for item in value
            )

    return values


# ============== DYNAMIC SEARCH INDEX ==============

def build_index():

    index = []

    for scheme in SCHEMES:

        names = [

            tokens(scheme.get(field))

            for field in (
                "name",
                "name_hindi",
                "name_hi"
            )
        ]

        keys = [
            tokens(key)
            for key in keyword_list(scheme)
        ]

        terms = set(

            word

            for phrase in names + keys

            for word in phrase
        )

        index.append(
            (scheme, names, keys, terms)
        )

    return index


INDEX = build_index()

FREQUENCY = Counter(

    word

    for _, _, _, terms in INDEX

    for word in terms
)


# ============== EXACT PHRASE MATCH ==============

def has_phrase(query, phrase):

    if not phrase:
        return False

    query_text = " " + " ".join(query) + " "

    phrase_text = " " + " ".join(phrase) + " "

    return phrase_text in query_text


# ============== SMART SCHEME SEARCH ==============

def search_schemes(message, top_k=3):

    query = tokens(message)

    if not query or top_k <= 0:
        return []

    query_set = set(query)

    ranked = []

    for scheme, names, keys, terms in INDEX:

        full_name = any(
            has_phrase(query, name)
            for name in names
        )

        full_key = any(
            has_phrase(query, key)
            for key in keys
        )

        common = query_set & terms

        score = sum(
            6 / FREQUENCY[word]
            for word in common
        )

        # Exact scheme name gets highest priority.

        if full_name:
            score += 30

        # Exact keyword match.

        if full_key:
            score += 12

        if score >= 5:

            ranked.append(
                (
                    score,
                    full_name,
                    full_key,
                    scheme
                )
            )


    # ============== SPELLING CORRECTION ==============

    if not ranked:

        for scheme, _, _, terms in INDEX:

            best = max(

                (
                    SequenceMatcher(
                        None, a, b
                    ).ratio()

                    for a in query_set

                    for b in terms

                    if len(a) >= 5
                    and len(b) >= 5
                ),

                default=0
            )

            if best >= 0.88:

                ranked.append(
                    (
                        best * 10,
                        False,
                        False,
                        scheme
                    )
                )


    # ============== NO MATCH ==============

    if not ranked:
        return []


    # ============== SORT RESULTS ==============

    ranked.sort(
        key=lambda item: item[0],
        reverse=True
    )

    exact = [
        item for item in ranked
        if item[1]
    ]


    # ============== MULTIPLE SCHEME COMPARISON ==============

    if exact:

        explicit = [
            item for item in ranked
            if item[2] and not item[1]
        ]

        comparison_words = (
            "compare",
            "difference",
            "versus",
            "vs",
            "तुलना",
            "अंतर"
        )

        if any(

            word in normalize(message).split()

            for word in comparison_words

        ):

            return [
                item[3]

                for item in (
                    exact + explicit
                )[:top_k]
            ]

        return [
            item[3]
            for item in exact[:top_k]
        ]


    # ============== RELEVANCE FILTER ==============

    best_score = ranked[0][0]

    return [

        item[3]

        for item in ranked

        if item[0] >= max(
            5, best_score * 0.65
        )

    ][:top_k]


# ============== ADVANCED INDIC NLP + RAG ==============

def search_schemes_nlp(
    question,
    top_k=3,
    preferred_language="auto"
):

    question = str(question or "").strip()

    if not question or top_k <= 0:
        return []

    # Analyze multilingual questions.

    analysis = analyze_query(
        question,
        preferred_language
    )

    normalized_query = analysis["search_query"]

    print(
        "NLP LANGUAGE:",
        analysis["language"],
        flush=True
    )

    print(
        "NLP INTENT:",
        analysis["intent"],
        flush=True
    )

    print(
        "NLP CATEGORY:",
        analysis["categories"],
        flush=True
    )

    print(
        "NLP SCHEMES:",
        analysis["schemes"],
        flush=True
    )

    print(
        "NLP SEARCH QUERY:",
        normalized_query,
        flush=True
    )

    # Preserve specific scheme names and
    # important details in the original question.

    results = search_schemes(
        question,
        top_k=top_k
    )

    # If no direct match is found, use
    # multilingual normalized search keywords.

    if (
        not results
        and normalized_query
        and normalize(normalized_query) != normalize(question)
    ):

        print(
            "USING INDIC NLP SEARCH",
            flush=True
        )

        results = search_schemes(
            normalized_query,
            top_k=top_k
        )

    results = list(results or [])

    print(
        "NLP RAG MATCHES:",
        len(results),
        flush=True
    )

    for scheme in results:

        print(
            "NLP RETRIEVED:",
            scheme.get("name"),
            flush=True
        )

    if not results:

        print(
            "NLP RAG: NO MATCH FOUND",
            flush=True
        )

    return results


# ============== ORIGINAL RAG CONTEXT ==============

def get_context(message, top_k=3):

    matches = search_schemes(
        message, top_k
    )

    if not matches:
        return NO_MATCH

    return json.dumps(
        matches,
        ensure_ascii=False
    )


# ============== MULTILINGUAL RAG CONTEXT ==============

def get_context_nlp(
    message,
    top_k=3,
    preferred_language="auto"
):

    matches = search_schemes_nlp(
        message,
        top_k=top_k,
        preferred_language=preferred_language
    )

    if not matches:
        return NO_MATCH

    return json.dumps(
        matches,
        ensure_ascii=False
    )


# ============== TEST RAG ENGINE ==============

if __name__ == "__main__":

    print("=" * 50)

    print(
        "UP JANSAHAYAK SMART RAG + INDIC NLP"
    )

    print(
        "TOTAL RECORDS:",
        len(SCHEMES)
    )

    print("=" * 50)

    test_questions = [

        (
            "What is PM Vidyalaxmi Scheme?",
            "en"
        ),

        (
            "What is PM Kisan Yojana?",
            "en"
        ),

        (
            "How can I get an education loan?",
            "en"
        ),

        (
            "What is MUDRA loan?",
            "en"
        ),

        (
            "सोलर पैनल कैसे लगवाएं",
            "hi"
        ),

        (
            "विधवा पेंशन क्या है",
            "hi"
        ),

        (
            "What is e-Shram card?",
            "en"
        ),

        (
            "scholership",
            "en"
        ),

        (
            "Students ke liye scholarship batao",
            "hinglish"
        ),

        (
            "हम किसान बानी हमरा खातिर कवन योजना बा",
            "bho"
        ),

        (
            "हमार बिटिया खातिर कवन योजना बा",
            "bho"
        ),

        (
            "ਮੈਂ ਕਿਸਾਨ ਹਾਂ ਮੇਰੇ ਲਈ ਕਿਹੜੀ ਯੋਜਨਾ ਹੈ",
            "pa"
        ),

        (
            "हमरे लगे पक्का घर नाहीं अहै",
            "awa"
        ),

        (
            "मेरे ताईं रोजगार की योजना बताओ",
            "braj"
        ),

        (
            "पीएम किसान योजना केतना पइसा देला",
            "bho"
        ),

        (
            "What is Lamborghini?",
            "en"
        )

    ]

    for question, language in test_questions:

        print("\n" + "=" * 50)

        print(
            "QUESTION:",
            question
        )

        results = search_schemes_nlp(

            question,

            top_k=3,

            preferred_language=language

        )

        if results:

            for scheme in results:

                print(
                    "MATCH:",
                    scheme["name"]
                )

        else:

            print("NO MATCH FOUND")

    print("\nSMART RAG ENGINE READY")

    print("INDIC NLP INTEGRATION READY")