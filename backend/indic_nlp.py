import re
import unicodedata


# ================= MULTILINGUAL VOCABULARY =================

KEYWORDS = {

    "farmer": [
        "farmer", "farmers", "farming", "agriculture",
        "kisan", "खेती", "किसान", "किसानी",
        "कृषि", "ਖੇਤੀ", "ਕਿਸਾਨ"
    ],

    "student": [
        "student", "students", "education",
        "college", "school", "vidyarthi",
        "छात्र", "विद्यार्थी", "पढ़ाई",
        "पढ़त", "पढ़ाई खातिर",
        "ਵਿਦਿਆਰਥੀ", "ਪੜ੍ਹਾਈ"
    ],

    "scholarship": [
        "scholarship", "scholarships",
        "छात्रवृत्ति", "स्कॉलरशिप",
        "वजीफा", "वज़ीफ़ा",
        "ਵਜ਼ੀਫ਼ਾ", "ਸਕਾਲਰਸ਼ਿਪ"
    ],

    "women": [
        "women", "woman", "mahila",
        "महिला", "औरत", "मेहरारू",
        "महतारी", "ਔਰਤ", "ਔਰਤਾਂ", "ਮਹਿਲਾ"
    ],

    "girl child": [
        "girl child", "daughter",
        "बेटी", "बिटिया", "लड़की",
        "बालिका", "ਕੁੜੀ", "ਧੀ"
    ],

    "housing": [
        "house", "housing", "home",
        "घर", "मकान", "आवास",
        "पक्का घर", "कच्चा घर",
        "ਘਰ", "ਮਕਾਨ"
    ],

    "health": [
        "health", "hospital", "medical",
        "treatment", "इलाज", "अस्पताल",
        "दवाई", "स्वास्थ्य",
        "ਇਲਾਜ", "ਹਸਪਤਾਲ", "ਸਿਹਤ"
    ],

    "employment": [
        "employment", "job", "rojgar",
        "नौकरी", "रोजगार", "रोज़गार",
        "बेरोजगार", "ਰੁਜ਼ਗਾਰ", "ਨੌਕਰੀ"
    ],

    "pension": [
        "pension", "old age",
        "पेंशन", "बुजुर्ग", "वृद्ध",
        "ਬਜ਼ੁਰਗ", "ਪੈਨਸ਼ਨ"
    ],

    "disability": [
        "disability", "disabled",
        "दिव्यांग", "विकलांग",
        "ਅਪਾਹਜ", "ਦਿਵਿਆਂਗ"
    ],

    "ration": [
        "ration", "food security",
        "राशन", "राशन कार्ड",
        "रासन", "ਰਾਸ਼ਨ", "ਰਾਸ਼ਨ ਕਾਰਡ"
    ]
}


# ================= SCHEME NAME RECOGNITION =================

SCHEME_ALIASES = {

    "PM KISAN": [
        "pm kisan", "pm-kisan",
        "पीएम किसान", "प्रधानमंत्री किसान",
        "किसान सम्मान निधि",
        "ਪੀਐਮ ਕਿਸਾਨ", "ਕਿਸਾਨ ਸਨਮਾਨ ਨਿਧੀ"
    ],

    "Ayushman Bharat": [
        "ayushman", "ayushman bharat",
        "आयुष्मान", "आयुष्मान कार्ड",
        "ਆਯੁਸ਼ਮਾਨ", "ਆਯੁਸ਼ਮਾਨ ਕਾਰਡ"
    ],

    "PM Awas Yojana": [
        "pm awas", "pmay",
        "पीएम आवास", "प्रधानमंत्री आवास",
        "ਆਵਾਸ ਯੋਜਨਾ"
    ],

    "UP Scholarship": [
        "up scholarship",
        "यूपी स्कॉलरशिप",
        "उत्तर प्रदेश छात्रवृत्ति",
        "ਯੂਪੀ ਸਕਾਲਰਸ਼ਿਪ"
    ],

    "PM Ujjwala Yojana": [
        "ujjwala", "ujwala",
        "उज्ज्वला", "उज्वला",
        "उज्जवला", "ਉੱਜਵਲਾ"
    ],

    "Kanya Sumangala Yojana": [
        "kanya sumangala",
        "कन्या सुमंगला",
        "सुमंगला योजना",
        "ਕੰਨਿਆ ਸੁਮੰਗਲਾ"
    ],

    "PM Fasal Bima Yojana": [
        "fasal bima", "crop insurance",
        "फसल बीमा", "फसल बीमा योजना",
        "ਫ਼ਸਲ ਬੀਮਾ"
    ],

    "Sukanya Samriddhi Yojana": [
        "sukanya samriddhi",
        "सुकन्या समृद्धि",
        "ਸੁਕੰਨਿਆ ਸਮ੍ਰਿੱਧੀ"
    ],

    "MGNREGA": [
        "mgnrega", "nrega",
        "मनरेगा", "नरेगा",
        "ਮਨਰੇਗਾ"
    ]
}


# ================= INTENT DETECTION =================

INTENTS = {

    "documents": [
        "documents", "document", "papers",
        "कागज", "कागज़", "दस्तावेज",
        "दस्तावेज़", "प्रमाण पत्र",
        "ਕਾਗਜ਼", "ਦਸਤਾਵੇਜ਼"
    ],

    "benefits": [
        "benefits", "benefit", "amount",
        "how much", "kitna paisa",
        "लाभ", "फायदा", "राशि",
        "कितना पैसा", "केतना पइसा",
        "कितने पैसे", "कितनो पैसा",
        "ਕਿੰਨੇ ਪੈਸੇ", "ਲਾਭ", "ਫਾਇਦਾ"
    ],

    "eligibility": [
        "eligibility", "eligible",
        "who can apply", "patrata",
        "पात्रता", "योग्यता",
        "केकरा मिली", "कौन पात्र",
        "ਯੋਗਤਾ", "ਕੌਣ ਅਪਲਾਈ"
    ],

    "application": [
        "apply", "application",
        "registration", "register",
        "आवेदन", "पंजीकरण",
        "फॉर्म", "फारम",
        "आवेदन कइसे", "फॉर्म कैसे",
        "ਅਰਜ਼ੀ", "ਅਪਲਾਈ", "ਫਾਰਮ"
    ],

    "deadline": [
        "deadline", "last date",
        "अंतिम तिथि", "आखिरी तारीख",
        "कब तक", "कब ले",
        "ਆਖਰੀ ਤਾਰੀਖ", "ਕਦੋਂ ਤੱਕ"
    ],

    "tracking": [
        "status", "track application",
        "आवेदन की स्थिति",
        "आवेदन कहाँ पहुँचा",
        "ਅਰਜ਼ੀ ਦੀ ਸਥਿਤੀ", "ਸਟੇਟਸ"
    ],

    "website": [
        "website", "portal", "official link",
        "वेबसाइट", "पोर्टल",
        "लिंक", "ਵੈੱਬਸਾਈਟ", "ਪੋਰਟਲ"
    ],

    "helpline": [
        "helpline", "contact number",
        "हेल्पलाइन", "संपर्क नंबर",
        "ਹੈਲਪਲਾਈਨ", "ਸੰਪਰਕ ਨੰਬਰ"
    ],

    "complete": [
        "full details", "complete information",
        "पूरी जानकारी", "पूरा जानकारी",
        "सब कुछ", "विस्तार से",
        "सगरी जानकारी", "सब बताईं",
        "ਪੂਰੀ ਜਾਣਕਾਰੀ", "ਸਾਰੀ ਜਾਣਕਾਰੀ"
    ]
}


# ================= TEXT NORMALIZATION =================

def normalize_text(text):

    text = unicodedata.normalize(
        "NFKC",
        str(text or "")
    )

    text = text.casefold()

    text = text.replace("\u200c", "")
    text = text.replace("\u200d", "")

    text = re.sub(
        r"[^\w\s\u0900-\u097F\u0A00-\u0A7F]",
        " ",
        text
    )

    return " ".join(text.split())


# ================= SAFE KEYWORD MATCHING =================

def keyword_matches(text, keyword):

    keyword = normalize_text(keyword)

    if not keyword:
        return False

    return f" {keyword} " in f" {text} "


# ================= SCRIPT DETECTION =================

def detect_language(text, preferred="auto"):

    supported = {
        "en", "hi", "hinglish",
        "bho", "pa", "awa", "braj"
    }

    if preferred in supported:
        return preferred

    text = str(text or "")

    if re.search(r"[\u0A00-\u0A7F]", text):
        return "pa"

    if re.search(r"[\u0900-\u097F]", text):

        bhojpuri_words = [
            "बानी", "रउआ", "हमरा",
            "केकरा", "केतना", "चाहीं"
        ]

        awadhi_words = [
            "अहै", "हमरे", "कउन"
        ]

        braj_words = [
            "ताईं", "मिलैगो", "तुमारौ",
            "तुम्हारौ"
        ]

        normalized = normalize_text(text)

        for word in bhojpuri_words:

            if keyword_matches(normalized, word):
                return "bho"

        for word in awadhi_words:

            if keyword_matches(normalized, word):
                return "awa"

        for word in braj_words:

            if keyword_matches(normalized, word):
                return "braj"

        return "hi"

    roman_hindi = [
        "hai", "hain", "kya", "kaise",
        "mujhe", "mera", "liye",
        "kitna", "chahiye"
    ]

    normalized = normalize_text(text)

    if any(
        keyword_matches(normalized, word)
        for word in roman_hindi
    ):
        return "hinglish"

    return "en"


# ================= CATEGORY EXTRACTION =================

def extract_categories(text):

    text = normalize_text(text)

    categories = []

    for category, aliases in KEYWORDS.items():

        if any(
            keyword_matches(text, alias)
            for alias in aliases
        ):

            categories.append(category)

    return categories


# ================= SCHEME EXTRACTION =================

def extract_schemes(text):

    text = normalize_text(text)

    schemes = []

    for scheme, aliases in SCHEME_ALIASES.items():

        if any(
            keyword_matches(text, alias)
            for alias in aliases
        ):

            schemes.append(scheme)

    return schemes


# ================= QUESTION INTENT =================

def detect_intent(text):

    text = normalize_text(text)

    matches = []

    for intent, aliases in INTENTS.items():

        if any(
            keyword_matches(text, alias)
            for alias in aliases
        ):

            matches.append(intent)

    if "complete" in matches:
        return "complete"

    if len(matches) > 1:
        return "complex"

    if matches:
        return matches[0]

    return "general"


# ================= SEARCH QUERY GENERATION =================

def build_search_query(text):

    normalized = normalize_text(text)

    schemes = extract_schemes(normalized)

    categories = extract_categories(normalized)

    if schemes:

        return " ".join(schemes)

    if categories:

        return " ".join(categories)

    return normalized


# ================= MAIN NLP PIPELINE =================

def analyze_query(text, preferred_language="auto"):

    return {

        "original_query": text,

        "normalized_query": normalize_text(text),

        "language": detect_language(
            text,
            preferred_language
        ),

        "intent": detect_intent(text),

        "categories": extract_categories(text),

        "schemes": extract_schemes(text),

        "search_query": build_search_query(text)

    }


# ================= LOCAL TESTING =================

if __name__ == "__main__":

    test_questions = [

        ("What are the benefits of PM Kisan?", "en"),

        ("पीएम किसान योजना में कितना पैसा मिलता है?", "hi"),

        ("Students ke liye scholarship batao", "hinglish"),

        ("हम किसान बानी हमरा खातिर कवन योजना बा", "bho"),

        ("ਕਿਸਾਨਾਂ ਲਈ ਕਿਹੜੀਆਂ ਯੋਜਨਾਵਾਂ ਹਨ", "pa"),

        ("हमरे लगे पक्का घर नाहीं अहै", "awa"),

        ("मेरे ताईं रोजगार की योजना बताओ", "braj"),

        ("हमार बिटिया खातिर कवन योजना बा", "bho")

    ]

    for question, language in test_questions:

        result = analyze_query(
            question,
            language
        )

        print("\n" + "=" * 50)

        print("QUESTION:", question)

        print("LANGUAGE:", result["language"])

        print("INTENT:", result["intent"])

        print("CATEGORY:", result["categories"])

        print("SCHEMES:", result["schemes"])

        print("SEARCH QUERY:", result["search_query"])

    print("\nINDIC NLP TEST COMPLETED")