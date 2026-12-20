import json
import shutil

from pathlib import Path
from datetime import datetime

from database import init_db, sync_schemes, database_stats


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "schemes.json"


# ============== NEW GOVERNMENT SCHEMES ==============

NEW_SCHEMES = [

    {
        "id": 6,
        "name": "Pradhan Mantri Ujjwala Yojana",
        "name_hindi": "प्रधानमंत्री उज्ज्वला योजना",
        "category": "women",

        "description": "LPG connection assistance for eligible women from poor households.",

        "description_hindi": "गरीब परिवारों की पात्र महिलाओं के लिए एलपीजी कनेक्शन सहायता योजना।",

        "eligibility": "Woman aged 18 or above from a qualifying poor household without an existing household LPG connection.",

        "eligibility_hindi": "18 वर्ष या उससे अधिक आयु की पात्र गरीब परिवार की महिला, जिसके परिवार में पहले से एलपीजी कनेक्शन नहीं है।",

        "benefits": "Deposit-free LPG connection and applicable scheme benefits.",

        "benefits_hindi": "बिना सुरक्षा जमा राशि के एलपीजी कनेक्शन और योजना के अन्य लागू लाभ।",

        "documents": [
            "KYC Form",
            "Aadhaar Card",
            "Family Composition Proof",
            "Bank Account Details",
            "Deprivation Declaration",
            "Address Proof if applicable"
        ],

        "documents_hindi": [
            "केवाईसी फॉर्म",
            "आधार कार्ड",
            "परिवार का विवरण",
            "बैंक खाते का विवरण",
            "निर्धारित वंचना घोषणा पत्र",
            "आवश्यक होने पर पता प्रमाण"
        ],

        "keywords": [
            "ujjwala", "pmuy", "lpg",
            "gas connection", "gas cylinder",
            "ujwala", "gas chulha",
            "उज्ज्वला", "गैस कनेक्शन",
            "गैस सिलेंडर", "रसोई गैस"
        ],

        "official_website": "https://www.pmuy.gov.in/",
        "source_url": "https://pmuy.gov.in/ujjwala2.html"
    },

    {
        "id": 7,
        "name": "Pradhan Mantri Fasal Bima Yojana",
        "name_hindi": "प्रधानमंत्री फसल बीमा योजना",
        "category": "farmer",

        "description": "Crop insurance against covered agricultural risks.",

        "description_hindi": "निर्धारित कृषि जोखिमों से फसल को होने वाले नुकसान के लिए बीमा योजना।",

        "eligibility": "Farmers cultivating notified crops in notified areas, with insurable interest and required cultivation records. Seasonal enrollment conditions apply.",

        "eligibility_hindi": "अधिसूचित क्षेत्रों में अधिसूचित फसल उगाने वाले किसान, जिनके पास आवश्यक खेती संबंधी प्रमाण हैं। मौसमी पंजीकरण नियम लागू हैं।",

        "benefits": "Insurance compensation for covered crop losses according to scheme and policy conditions.",

        "benefits_hindi": "योजना और बीमा पॉलिसी के नियमों के अनुसार फसल नुकसान पर बीमा मुआवजा।",

        "documents": [
            "Aadhaar Card",
            "Bank Account Details",
            "Land or Cultivation Records",
            "Sowing Proof if required"
        ],

        "documents_hindi": [
            "आधार कार्ड",
            "बैंक खाते का विवरण",
            "भूमि या खेती संबंधी दस्तावेज",
            "आवश्यक होने पर बुवाई का प्रमाण"
        ],

        "keywords": [
            "pmfby", "fasal bima",
            "crop insurance", "crop loss",
            "fasal nuksan",
            "फसल बीमा", "फसल नुकसान",
            "फसल मुआवजा"
        ],

        "official_website": "https://pmfby.gov.in/",
        "source_url": "https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=159760&lang=1&reg=3"
    },

    {
        "id": 8,
        "name": "PM Vishwakarma Yojana",
        "name_hindi": "पीएम विश्वकर्मा योजना",
        "category": "employment",

        "description": "Support for traditional self-employed artisans and craftspeople.",

        "description_hindi": "पारंपरिक स्वरोजगार करने वाले कारीगरों और शिल्पकारों के लिए सहायता योजना।",

        "eligibility": "Artisans aged 18 or above working in one of the 18 notified trades. Family, employment and previous government loan restrictions apply.",

        "eligibility_hindi": "18 वर्ष या उससे अधिक आयु के निर्धारित 18 पारंपरिक व्यवसायों में कार्यरत कारीगर। परिवार, रोजगार और पूर्व सरकारी ऋण संबंधी शर्तें लागू हैं।",

        "benefits": "Skill training, toolkit assistance up to Rs. 15000 and concessional enterprise loans up to Rs. 3 lakh in stages, subject to conditions.",

        "benefits_hindi": "कौशल प्रशिक्षण, 15000 रुपये तक टूलकिट सहायता और शर्तों के अनुसार चरणों में 3 लाख रुपये तक रियायती व्यवसाय ऋण।",

        "documents": [
            "Aadhaar Card",
            "Mobile Number",
            "Bank Account Details",
            "Ration Card or Family Details"
        ],

        "documents_hindi": [
            "आधार कार्ड",
            "मोबाइल नंबर",
            "बैंक खाते का विवरण",
            "राशन कार्ड या परिवार का विवरण"
        ],

        "keywords": [
            "vishwakarma", "artisan",
            "carpenter", "tailor", "potter",
            "karigar", "silai",
            "विश्वकर्मा", "कारीगर",
            "बढ़ई", "दर्जी", "कुम्हार"
        ],

        "official_website": "https://pmvishwakarma.gov.in/",
        "source_url": "https://ncs.gov.in/pmVishwakarmaScheme"
    },

    {
        "id": 9,
        "name": "Atal Pension Yojana",
        "name_hindi": "अटल पेंशन योजना",
        "category": "pension",

        "description": "A voluntary contribution-based retirement pension scheme.",

        "description_hindi": "अंशदान आधारित स्वैच्छिक सेवानिवृत्ति पेंशन योजना।",

        "eligibility": "Indian citizens aged 18 to 40 with an eligible savings account. People who are or have been income-tax payers cannot open new accounts under the applicable rules.",

        "eligibility_hindi": "18 से 40 वर्ष के भारतीय नागरिक जिनके पास पात्र बचत खाता है। लागू नियमों के अनुसार वर्तमान या पूर्व आयकरदाता नया खाता नहीं खोल सकते।",

        "benefits": "Guaranteed minimum monthly pension between Rs. 1000 and Rs. 5000 after age 60, depending on the selected pension and contributions.",

        "benefits_hindi": "चुनी गई पेंशन और अंशदान के अनुसार 60 वर्ष की आयु के बाद 1000 से 5000 रुपये तक न्यूनतम मासिक पेंशन।",

        "documents": [
            "Savings Bank or Post Office Account",
            "Nominee Details",
            "Identity and Enrollment Documents"
        ],

        "documents_hindi": [
            "बैंक या डाकघर बचत खाता",
            "नामांकित व्यक्ति का विवरण",
            "पहचान और पंजीकरण दस्तावेज"
        ],

        "keywords": [
            "atal pension", "apy",
            "retirement pension",
            "atal pension yojana",
            "अटल पेंशन",
            "सेवानिवृत्ति पेंशन"
        ],

        "official_website": "https://pfrda.org.in/",
        "source_url": "https://pfrda.org.in/web/pfrda/w/faqs/atal-pension-yojana"
    },

    {
        "id": 10,
        "name": "UP Old Age Pension Scheme",
        "name_hindi": "उत्तर प्रदेश वृद्धावस्था पेंशन योजना",
        "category": "senior_citizen",

        "description": "Financial assistance for eligible elderly residents of Uttar Pradesh.",

        "description_hindi": "उत्तर प्रदेश के पात्र बुजुर्ग नागरिकों के लिए आर्थिक सहायता।",

        "eligibility": "Elderly UP residents meeting the applicable age, income and government pension conditions. Verify current thresholds on the official portal.",

        "eligibility_hindi": "उत्तर प्रदेश के बुजुर्ग निवासी जो निर्धारित आयु, आय और पेंशन संबंधी शर्तें पूरी करते हैं। वर्तमान नियम आधिकारिक पोर्टल पर जांचें।",

        "benefits": "Regular financial assistance through the government pension system.",

        "benefits_hindi": "सरकारी पेंशन व्यवस्था के माध्यम से नियमित आर्थिक सहायता।",

        "documents": [
            "Aadhaar Card",
            "Age Proof",
            "Income Certificate",
            "Bank Passbook",
            "Photograph",
            "Family Register if applicable"
        ],

        "documents_hindi": [
            "आधार कार्ड",
            "आयु प्रमाण पत्र",
            "आय प्रमाण पत्र",
            "बैंक पासबुक",
            "फोटो",
            "लागू होने पर परिवार रजिस्टर"
        ],

        "keywords": [
            "old age pension",
            "senior citizen pension",
            "vridha pension", "budhapa pension",
            "vridhavastha",
            "वृद्धावस्था पेंशन",
            "बुढ़ापा पेंशन",
            "वृद्ध पेंशन"
        ],

        "official_website": "https://sspy-up.gov.in/",
        "source_url": "https://mau.nic.in/en/scheme/national-old-age-pension-scheme/"
    },

    {
        "id": 11,
        "name": "UP Divyang Pension Scheme",
        "name_hindi": "उत्तर प्रदेश दिव्यांग पेंशन योजना",
        "category": "disability",

        "description": "Financial assistance for eligible persons with disabilities in Uttar Pradesh.",

        "description_hindi": "उत्तर प्रदेश के पात्र दिव्यांग नागरिकों के लिए आर्थिक सहायता योजना।",

        "eligibility": "Applicants must meet official disability certification, residence, income and other applicable conditions.",

        "eligibility_hindi": "आवेदक को निर्धारित दिव्यांगता प्रमाण, निवास, आय और अन्य लागू शर्तें पूरी करनी होंगी।",

        "benefits": "Regular pension assistance according to applicable state government rules.",

        "benefits_hindi": "राज्य सरकार के लागू नियमों के अनुसार नियमित पेंशन सहायता।",

        "documents": [
            "Disability Certificate",
            "Income Proof",
            "Other documents required by the pension portal"
        ],

        "documents_hindi": [
            "दिव्यांगता प्रमाण पत्र",
            "आय प्रमाण",
            "पेंशन पोर्टल द्वारा निर्धारित अन्य दस्तावेज"
        ],

        "keywords": [
            "divyang pension",
            "disability pension",
            "viklang pension",
            "divyangjan",
            "दिव्यांग पेंशन",
            "विकलांग पेंशन"
        ],

        "official_website": "https://sspy-up.gov.in/",
        "source_url": "https://saharanpur.nic.in/scheme/divyang-pension-scheme/"
    }
]


# ============== DATASET EXPANSION ==============

def expand_dataset():

    with DATA_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        original = json.load(file)

    if isinstance(original, dict):
        schemes = original["schemes"]
    else:
        schemes = original

    if not isinstance(schemes, list):
        raise ValueError("Invalid dataset format")

    old_count = len(schemes)

    backup_path = DATA_PATH.with_name(
        "schemes_backup_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".json"
    )

    shutil.copy2(DATA_PATH, backup_path)

    print("Backup created:", backup_path.name)

    existing_names = {
        str(scheme.get("name", "")).strip().casefold()
        for scheme in schemes
    }

    existing_ids = {
        str(scheme["id"])
        for scheme in schemes
    }

    added = 0

    for scheme in NEW_SCHEMES:

        name = scheme["name"].strip().casefold()

        if name in existing_names:

            print("Skipped existing:", scheme["name"])
            continue

        scheme = dict(scheme)

        while str(scheme["id"]) in existing_ids:
            scheme["id"] += 1

        schemes.append(scheme)

        existing_names.add(name)
        existing_ids.add(str(scheme["id"]))

        added += 1

        print("Added:", scheme["name"])

    temp_path = DATA_PATH.with_suffix(".tmp")

    with temp_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            original,
            file,
            indent=4,
            ensure_ascii=False
        )

    temp_path.replace(DATA_PATH)

    print("\nPrevious schemes:", old_count)
    print("New schemes added:", added)
    print("Total schemes:", len(schemes))

    init_db()
    sync_schemes()

    print("\nDatabase statistics:")

    print(json.dumps(
        database_stats(),
        indent=4
    ))

    print("\nDATASET EXPANSION COMPLETE")


if __name__ == "__main__":
    expand_dataset()