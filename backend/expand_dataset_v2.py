import json
import re
import shutil

from pathlib import Path
from datetime import datetime

from database import init_db, sync_schemes, database_stats


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "schemes.json"


# ============== SCHEME BUILDER ==============

def make_scheme(
    id, name, hindi, category,
    benefits, benefits_hi,
    eligibility, eligibility_hi,
    keywords, website,
    record_type="scheme"
):
    return {
        "id": id,
        "name": name,
        "name_hindi": hindi,
        "category": category,
        "description": benefits,
        "description_hindi": benefits_hi,
        "benefits": benefits,
        "benefits_hindi": benefits_hi,
        "eligibility": eligibility,
        "eligibility_hindi": eligibility_hi,
        "documents": [],
        "documents_hindi": [],
        "keywords": keywords.split("|"),
        "official_website": website,
        "source_url": website,
        "record_type": record_type,
        "verification_required": True,
        "documents_verified": False,
        "eligibility_verified": False
    }


# ============== NEW SCHEMES ==============

NEW_SCHEMES = [

    make_scheme(
        12,
        "PM SVANidhi Yojana",
        "पीएम स्वनिधि योजना",
        "employment",
        "Working capital loans for eligible street vendors.",
        "पात्र रेहड़ी पटरी विक्रेताओं के लिए ऋण सहायता।",
        "Street vendors meeting scheme and local authority conditions.",
        "योजना और स्थानीय निकाय की शर्तें पूरी करने वाले विक्रेता।",
        "svanidhi|street vendor|rehri|thela|स्वनिधि|रेहड़ी|ठेला",
        "https://pmsvanidhi.mohua.gov.in/"
    ),

    make_scheme(
        13,
        "Pradhan Mantri MUDRA Yojana",
        "प्रधानमंत्री मुद्रा योजना",
        "employment",
        "Loan assistance for eligible micro businesses.",
        "पात्र छोटे व्यवसायों के लिए ऋण सहायता।",
        "Micro enterprises satisfying scheme and lender requirements.",
        "योजना और बैंक की शर्तें पूरी करने वाले छोटे व्यवसाय।",
        "mudra|pmmy|business loan|shop loan|मुद्रा|व्यवसाय ऋण",
        "https://www.mudra.org.in/"
    ),

    make_scheme(
        14,
        "Prime Minister Employment Generation Programme",
        "प्रधानमंत्री रोजगार सृजन कार्यक्रम",
        "employment",
        "Credit-linked subsidy for eligible new enterprises.",
        "पात्र नए उद्यमों के लिए ऋण आधारित सब्सिडी।",
        "Applicants satisfying current PMEGP requirements.",
        "वर्तमान पीएमईजीपी नियमों को पूरा करने वाले आवेदक।",
        "pmegp|self employment|business subsidy|स्वरोजगार|रोजगार सृजन",
        "https://www.kviconline.gov.in/pmegpeportal/"
    ),

    make_scheme(
        15,
        "PM Shram Yogi Maandhan Yojana",
        "प्रधानमंत्री श्रम योगी मानधन योजना",
        "pension",
        "Contribution-based retirement pension for eligible unorganised workers.",
        "पात्र असंगठित श्रमिकों के लिए अंशदान आधारित पेंशन।",
        "Workers satisfying age, income and social security requirements.",
        "आयु, आय और सामाजिक सुरक्षा की शर्तें पूरी करने वाले श्रमिक।",
        "shram yogi|maandhan|pmsym|worker pension|मानधन|मजदूर पेंशन",
        "https://maandhan.in/"
    ),

    make_scheme(
        16,
        "e-Shram Registration",
        "ई-श्रम पंजीकरण",
        "employment",
        "Worker registration and information about linked welfare services. Cash benefits are not guaranteed.",
        "श्रमिक पंजीकरण और कल्याण सेवाओं की जानकारी। नकद लाभ की गारंटी नहीं है।",
        "Unorganised workers meeting registration requirements.",
        "पंजीकरण की शर्तें पूरी करने वाले असंगठित श्रमिक।",
        "eshram|e shram|labour card|worker card|ई श्रम|श्रम कार्ड",
        "https://eshram.gov.in/",
        "service"
    ),

    make_scheme(
        17,
        "Pradhan Mantri Jeevan Jyoti Bima Yojana",
        "प्रधानमंत्री जीवन ज्योति बीमा योजना",
        "insurance",
        "Renewable life insurance protection.",
        "नवीकरण योग्य जीवन बीमा सुरक्षा।",
        "Eligible account holders meeting age and premium conditions.",
        "आयु और प्रीमियम की शर्तें पूरी करने वाले पात्र खाताधारक।",
        "pmjjby|jeevan jyoti|life insurance|जीवन ज्योति|जीवन बीमा",
        "https://jansuraksha.gov.in/"
    ),

    make_scheme(
        18,
        "Pradhan Mantri Suraksha Bima Yojana",
        "प्रधानमंत्री सुरक्षा बीमा योजना",
        "insurance",
        "Insurance against covered accidental death or disability.",
        "बीमा नियमों के अनुसार दुर्घटना से मृत्यु या दिव्यांगता पर सुरक्षा।",
        "Eligible account holders satisfying enrollment requirements.",
        "पंजीकरण की शर्तें पूरी करने वाले पात्र खाताधारक।",
        "pmsby|suraksha bima|accident insurance|सुरक्षा बीमा|दुर्घटना बीमा",
        "https://jansuraksha.gov.in/"
    ),

    make_scheme(
        19,
        "Pradhan Mantri Jan Dhan Yojana",
        "प्रधानमंत्री जन धन योजना",
        "banking",
        "Basic savings accounts and applicable banking services.",
        "बुनियादी बचत खाते और लागू बैंकिंग सेवाएं।",
        "Applicants meeting account opening and KYC requirements.",
        "बैंक खाता खोलने और केवाईसी की शर्तें पूरी करने वाले आवेदक।",
        "jan dhan|pmjdy|bank account|zero balance|जन धन|बैंक खाता",
        "https://pmjdy.gov.in/"
    ),

    make_scheme(
        20,
        "Sukanya Samriddhi Yojana",
        "सुकन्या समृद्धि योजना",
        "women",
        "Long-term savings scheme for girl children.",
        "बालिकाओं के लिए लंबी अवधि की बचत योजना।",
        "Guardians opening accounts for eligible girls under applicable age and account rules.",
        "आयु और खाता नियमों के अनुसार पात्र बालिकाओं के अभिभावक।",
        "sukanya|ssy|girl savings|beti saving|सुकन्या|बेटी बचत",
        "https://www.indiapost.gov.in/"
    ),

    make_scheme(
        21,
        "Pradhan Mantri Matru Vandana Yojana",
        "प्रधानमंत्री मातृ वंदना योजना",
        "women",
        "Financial maternity assistance under applicable scheme stages.",
        "योजना के लागू चरणों के अनुसार मातृत्व आर्थिक सहायता।",
        "Pregnant and lactating women meeting scheme conditions.",
        "योजना की शर्तें पूरी करने वाली गर्भवती और स्तनपान कराने वाली महिलाएं।",
        "pmmvy|matru vandana|pregnancy|maternity|मातृ वंदना|गर्भवती",
        "https://wcd.gov.in/"
    ),

    make_scheme(
        22,
        "Janani Suraksha Yojana",
        "जननी सुरक्षा योजना",
        "health",
        "Maternal healthcare and institutional delivery assistance.",
        "मातृ स्वास्थ्य और संस्थागत प्रसव सहायता।",
        "Pregnant women satisfying applicable programme requirements.",
        "कार्यक्रम की लागू शर्तें पूरी करने वाली गर्भवती महिलाएं।",
        "janani suraksha|jsy|hospital delivery|जननी सुरक्षा|प्रसव",
        "https://nhm.gov.in/"
    ),

    make_scheme(
        23,
        "UP National Family Benefit Scheme",
        "राष्ट्रीय पारिवारिक लाभ योजना",
        "social_welfare",
        "Financial assistance to eligible families after the death of a breadwinner.",
        "कमाऊ सदस्य की मृत्यु के बाद पात्र परिवारों को आर्थिक सहायता।",
        "Families satisfying income, residence and other official conditions.",
        "आय, निवास और अन्य आधिकारिक शर्तें पूरी करने वाले परिवार।",
        "nfbs|parivarik labh|family benefit|पारिवारिक लाभ|मृत्यु सहायता",
        "https://samajkalyan.up.gov.in/"
    ),

    make_scheme(
        24,
        "One Nation One Ration Card",
        "एक देश एक राशन कार्ड",
        "food",
        "Nationwide portability of eligible ration benefits.",
        "पात्र राशन लाभों की देशभर में पोर्टेबिलिटी।",
        "Existing eligible NFSA beneficiaries under portability rules.",
        "पोर्टेबिलिटी नियमों के अनुसार पात्र एनएफएसए लाभार्थी।",
        "onorc|ration card|ration|food grains|राशन कार्ड|अनाज",
        "https://nfsa.gov.in/",
        "service"
    ),

    make_scheme(
        25,
        "UP ODOP Training and Toolkit Scheme",
        "एक जिला एक उत्पाद प्रशिक्षण एवं टूलकिट योजना",
        "employment",
        "Skill training and applicable toolkit assistance.",
        "कौशल प्रशिक्षण और लागू टूलकिट सहायता।",
        "Eligible UP applicants satisfying ODOP programme rules.",
        "ओडीओपी कार्यक्रम की शर्तें पूरी करने वाले उत्तर प्रदेश के आवेदक।",
        "odop|toolkit|one district one product|ओडीओपी|एक जिला एक उत्पाद",
        "https://odopup.in/"
    ),

    make_scheme(
        26,
        "National Apprenticeship Promotion Scheme",
        "राष्ट्रीय प्रशिक्षुता प्रोत्साहन योजना",
        "employment",
        "Workplace training and applicable stipend support.",
        "कार्यस्थल प्रशिक्षण और लागू वजीफा सहायता।",
        "Applicants satisfying apprenticeship education, trade and age requirements.",
        "शिक्षा, व्यवसाय और आयु संबंधी प्रशिक्षुता नियम पूरे करने वाले आवेदक।",
        "naps|apprenticeship|industrial training|प्रशिक्षुता|अप्रेंटिसशिप",
        "https://www.apprenticeshipindia.gov.in/"
    ),

    make_scheme(
        27,
        "PM Vidyalaxmi Scheme",
        "पीएम विद्यालक्ष्मी योजना",
        "student",
        "Higher education loans and applicable interest support.",
        "उच्च शिक्षा ऋण और लागू ब्याज सहायता।",
        "Students admitted to eligible institutions under scheme and lender rules.",
        "योजना और बैंक नियमों के अनुसार पात्र संस्थानों में प्रवेश प्राप्त विद्यार्थी।",
        "vidyalaxmi|vidyalakshmi|education loan|student loan|college fees|विद्यालक्ष्मी|शिक्षा ऋण",
        "https://pmvidyalaxmi.co.in/"
    ),

    make_scheme(
        28,
        "Soil Health Card Scheme",
        "मृदा स्वास्थ्य कार्ड योजना",
        "farmer",
        "Soil testing and nutrient management recommendations.",
        "मिट्टी परीक्षण और पोषक तत्व प्रबंधन संबंधी सुझाव।",
        "Farmers accessing participating agricultural services.",
        "संबंधित कृषि सेवाओं का उपयोग करने वाले किसान।",
        "soil health|soil testing|soil card|मृदा स्वास्थ्य|मिट्टी जांच",
        "https://soilhealth.dac.gov.in/"
    ),

    make_scheme(
        29,
        "National Agriculture Market eNAM",
        "राष्ट्रीय कृषि बाजार ई-नाम",
        "farmer",
        "Agricultural market information and electronic trading facilities.",
        "कृषि बाजार की जानकारी और इलेक्ट्रॉनिक व्यापार सुविधाएं।",
        "Farmers and eligible market participants meeting registration rules.",
        "पंजीकरण नियमों को पूरा करने वाले किसान और बाजार प्रतिभागी।",
        "enam|e nam|mandi|crop selling|ई नाम|मंडी|फसल बिक्री",
        "https://www.enam.gov.in/",
        "service"
    ),

    make_scheme(
        30,
        "PM Surya Ghar Muft Bijli Yojana",
        "पीएम सूर्य घर मुफ्त बिजली योजना",
        "energy",
        "Applicable subsidies for residential rooftop solar systems.",
        "घरेलू रूफटॉप सोलर सिस्टम के लिए लागू सब्सिडी।",
        "Residential electricity consumers satisfying installation and DISCOM conditions.",
        "स्थापना और बिजली वितरण कंपनी की शर्तें पूरी करने वाले घरेलू उपभोक्ता।",
        "surya ghar|solar panel|solar subsidy|rooftop solar|सूर्य घर|सोलर पैनल|बिजली",
        "https://www.pmsuryaghar.gov.in/"
    ),

    make_scheme(
        31,
        "UP Widow Pension Scheme",
        "उत्तर प्रदेश निराश्रित महिला पेंशन योजना",
        "women",
        "Regular pension assistance for eligible widows.",
        "पात्र विधवा महिलाओं के लिए नियमित पेंशन सहायता।",
        "Applicants satisfying UP residence, widowhood, income and pension requirements.",
        "उत्तर प्रदेश निवास, विधवा स्थिति, आय और पेंशन की शर्तें पूरी करने वाली आवेदक।",
        "widow pension|vidhwa pension|nirashrit mahila|विधवा पेंशन|निराश्रित महिला",
        "https://sspy-up.gov.in/"
    )
]


# ============== DATASET EXPANSION ==============

def normalize_name(name):
    return re.sub(
        r"[\W_]+", "", str(name).casefold()
    )


def expand_dataset():

    if not DATA_PATH.is_file():
        raise FileNotFoundError(DATA_PATH)

    with DATA_PATH.open(
        "r", encoding="utf-8-sig"
    ) as file:
        original = json.load(file)

    schemes = (
        original.get("schemes")
        if isinstance(original, dict)
        else original
    )

    if not isinstance(schemes, list):
        raise ValueError("Invalid dataset format")

    old_count = len(schemes)

    backup = DATA_PATH.with_name(
        "schemes_backup_v2_"
        + datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        + ".json"
    )

    shutil.copy2(DATA_PATH, backup)

    print("BACKUP CREATED:", backup.name)

    existing_names = {
        normalize_name(s["name"]) for s in schemes
    }

    existing_ids = {
        str(s["id"]) for s in schemes
    }

    if len(existing_ids) != len(schemes):
        raise ValueError("Duplicate scheme IDs")

    added = 0

    for record in NEW_SCHEMES:

        scheme = dict(record)

        name = normalize_name(scheme["name"])

        if name in existing_names:
            print("SKIPPED:", scheme["name"])
            continue

        while str(scheme["id"]) in existing_ids:
            scheme["id"] += 1

        schemes.append(scheme)

        existing_names.add(name)
        existing_ids.add(str(scheme["id"]))

        added += 1

        print("ADDED:", scheme["name"])

    temp_path = DATA_PATH.with_suffix(".tmp")

    try:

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

        init_db()
        sync_schemes()

    except Exception:

        shutil.copy2(backup, DATA_PATH)

        if temp_path.exists():
            temp_path.unlink()

        print("ORIGINAL JSON RESTORED")
        raise

    print("\n" + "=" * 50)

    print("PREVIOUS RECORDS:", old_count)
    print("NEW RECORDS ADDED:", added)
    print("TOTAL RECORDS:", len(schemes))

    print("\nDATABASE STATISTICS:")

    print(json.dumps(
        database_stats(),
        indent=4
    ))

    print("=" * 50)

    print("DATASET EXPANSION V2 COMPLETE")


if __name__ == "__main__":

    print("UP JANSAHAYAK DATASET EXPANSION V2")

    expand_dataset()