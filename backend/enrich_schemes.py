import json
import shutil
from pathlib import Path
from datetime import datetime


# ============ DATABASE PATH ============

DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "schemes.json"
)


# ============ SCHEME INFORMATION ============

UPDATES = {

    "PM Kisan Samman Nidhi": {

        "benefits":
            "Rs. 6000 annually in three installments of Rs. 2000 through DBT.",

        "benefits_hindi":
            "सालाना 6000 रुपये, 2000 रुपये की तीन किस्तों में सीधे बैंक खाते में।",

        "eligibility":
            "Eligible landholding farmer families, subject to government exclusion rules.",

        "eligibility_hindi":
            "सरकारी अपात्रता नियमों के अधीन पात्र भूमिधारक किसान परिवार।",

        "application_steps": [
            "Visit pmkisan.gov.in.",
            "Select New Farmer Registration.",
            "Complete the official registration form.",
            "Complete required e-KYC and land verification.",
            "Check beneficiary status on the portal."
        ],

        "application_steps_hindi": [
            "pmkisan.gov.in वेबसाइट खोलें।",
            "न्यू फार्मर रजिस्ट्रेशन चुनें।",
            "आधिकारिक पंजीकरण फॉर्म भरें।",
            "आवश्यक ई-केवाईसी और भूमि सत्यापन पूरा करें।",
            "पोर्टल पर लाभार्थी स्थिति जांचें।"
        ],

        "source_url":
            "https://pmkisan.gov.in/"
    },


    "Ayushman Bharat PM-JAY": {

        "benefits":
            "Health coverage up to Rs. 5 lakh per eligible family per year for covered secondary and tertiary hospitalization.",

        "benefits_hindi":
            "पात्र परिवार को निर्धारित अस्पताल उपचार के लिए सालाना 5 लाख रुपये तक का स्वास्थ्य कवरेज।",

        "application_steps": [
            "Check eligibility on the official beneficiary portal.",
            "Contact an Ayushman Mitra at an empanelled hospital.",
            "Complete beneficiary identity verification.",
            "Obtain the Ayushman card if eligible."
        ],

        "application_steps_hindi": [
            "आधिकारिक लाभार्थी पोर्टल पर पात्रता जांचें।",
            "सूचीबद्ध अस्पताल में आयुष्मान मित्र से संपर्क करें।",
            "लाभार्थी पहचान सत्यापन पूरा करें।",
            "पात्र होने पर आयुष्मान कार्ड प्राप्त करें।"
        ],

        "helpline": "14555",

        "source_url":
            "https://beneficiary.nha.gov.in/"
    },


    "Pradhan Mantri Ujjwala Yojana": {

        "benefits":
            "Deposit-free LPG connection, first LPG refill and stove without charge under applicable PMUY rules.",

        "benefits_hindi":
            "लागू नियमों के अनुसार बिना सुरक्षा जमा के गैस कनेक्शन, पहला रिफिल और गैस चूल्हा निःशुल्क।",

        "eligibility":
            "Woman aged 18 or above from a qualifying poor household without an existing household LPG connection.",

        "eligibility_hindi":
            "18 वर्ष या अधिक आयु की पात्र गरीब परिवार की महिला, जिसके परिवार में पहले से एलपीजी कनेक्शन नहीं है।",

        "documents": [
            "KYC application form",
            "Applicant Aadhaar",
            "Adult family members Aadhaar copies",
            "Family composition proof",
            "Bank passbook or cancelled cheque",
            "Deprivation declaration",
            "Address proof where applicable"
        ],

        "documents_hindi": [
            "केवाईसी आवेदन पत्र",
            "आवेदक का आधार कार्ड",
            "वयस्क परिवार सदस्यों के आधार की प्रतियां",
            "परिवार का विवरण",
            "बैंक पासबुक या निरस्त चेक",
            "वंचना घोषणा पत्र",
            "आवश्यक होने पर पता प्रमाण"
        ],

        "application_steps": [
            "Open the official PMUY website.",
            "Select new LPG connection.",
            "Choose an LPG company or distributor.",
            "Submit the required form and documents."
        ],

        "application_steps_hindi": [
            "आधिकारिक उज्ज्वला वेबसाइट खोलें।",
            "नया गैस कनेक्शन चुनें।",
            "गैस कंपनी या वितरक चुनें।",
            "आवेदन पत्र और आवश्यक दस्तावेज जमा करें।"
        ],

        "offline_application":
            "Submit the application at an LPG distributor.",

        "offline_application_hindi":
            "गैस वितरक के कार्यालय में आवेदन जमा करें।",

        "helpline": "14438 (Ujjwala)",

        "documents_verified": True,

        "eligibility_verified": True,

        "source_url":
            "https://pmuy.gov.in/ujjwala2.html"
    },


    "Atal Pension Yojana": {

        "benefits":
            "Guaranteed minimum pension of Rs. 1000 to Rs. 5000 per month after age 60, depending on contributions.",

        "benefits_hindi":
            "अंशदान के अनुसार 60 वर्ष की आयु के बाद 1000 से 5000 रुपये तक न्यूनतम मासिक पेंशन।",

        "eligibility":
            "Indian citizens aged 18 to 40 with an eligible savings account. Income-tax payers are excluded from new enrollment under applicable rules.",

        "eligibility_hindi":
            "18 से 40 वर्ष के भारतीय नागरिक जिनके पास पात्र बचत खाता है। लागू नियमों के अनुसार आयकरदाता नया पंजीकरण नहीं कर सकते।",

        "application_steps": [
            "Contact your bank or post office.",
            "Complete the APY enrollment form.",
            "Select the pension amount.",
            "Authorize contribution deductions."
        ],

        "application_steps_hindi": [
            "अपने बैंक या डाकघर से संपर्क करें।",
            "अटल पेंशन योजना का फॉर्म भरें।",
            "पेंशन राशि चुनें।",
            "नियमित अंशदान की कटौती अधिकृत करें।"
        ],

        "source_url":
            "https://pfrda.org.in/w/faqs/atal-pension-yojana"
    },


    "UP Old Age Pension Scheme": {

        "benefits":
            "Rs. 1000 per month according to the published UP district scheme information, subject to applicable rules.",

        "benefits_hindi":
            "प्रकाशित जिला योजना जानकारी के अनुसार लागू नियमों के अधीन 1000 रुपये प्रतिमाह।",

        "eligibility":
            "UP residents aged 60 or above meeting the prescribed income and pension conditions.",

        "eligibility_hindi":
            "60 वर्ष या अधिक आयु के उत्तर प्रदेश निवासी जो निर्धारित आय और पेंशन संबंधी शर्तें पूरी करते हैं।",

        "documents": [
            "Age proof",
            "Income certificate",
            "Aadhaar Card",
            "Bank passbook",
            "Passport size photograph",
            "Family register for rural applicants"
        ],

        "documents_hindi": [
            "आयु प्रमाण पत्र",
            "आय प्रमाण पत्र",
            "आधार कार्ड",
            "बैंक पासबुक",
            "पासपोर्ट आकार का फोटो",
            "ग्रामीण आवेदकों के लिए परिवार रजिस्टर"
        ],

        "application_steps": [
            "Open the integrated pension portal.",
            "Select Old Age Pension.",
            "Complete the online application.",
            "Submit the required documents.",
            "Complete departmental verification."
        ],

        "application_steps_hindi": [
            "एकीकृत पेंशन पोर्टल खोलें।",
            "वृद्धावस्था पेंशन चुनें।",
            "ऑनलाइन आवेदन भरें।",
            "आवश्यक दस्तावेज जमा करें।",
            "विभागीय सत्यापन पूरा करें।"
        ],

        "offline_application":
            "Visit a Jan Suvidha Kendra for application assistance.",

        "offline_application_hindi":
            "आवेदन सहायता के लिए जन सुविधा केंद्र जाएं।",

        "source_url":
            "https://mau.nic.in/en/scheme/national-old-age-pension-scheme/"
    },


    "Pradhan Mantri Jeevan Jyoti Bima Yojana": {

        "benefits":
            "Life insurance cover of Rs. 2 lakh for covered death. Published annual premium is Rs. 436, subject to revision.",

        "benefits_hindi":
            "बीमा नियमों के अनुसार मृत्यु पर 2 लाख रुपये का जीवन बीमा। प्रकाशित वार्षिक प्रीमियम 436 रुपये है, जिसमें बदलाव संभव है।",

        "eligibility":
            "Eligible bank or post office account holders aged 18 to 50 at enrollment.",

        "eligibility_hindi":
            "पंजीकरण के समय 18 से 50 वर्ष की आयु के पात्र बैंक या डाकघर खाताधारक।",

        "application_steps": [
            "Contact a participating bank or post office.",
            "Submit the insurance enrollment form.",
            "Provide consent for premium auto-debit."
        ],

        "application_steps_hindi": [
            "संबंधित बैंक या डाकघर से संपर्क करें।",
            "बीमा पंजीकरण फॉर्म जमा करें।",
            "प्रीमियम की स्वतः कटौती की सहमति दें।"
        ],

        "source_url":
            "https://www.financialservices.gov.in/pmjjby"
    },


    "Pradhan Mantri Suraksha Bima Yojana": {

        "benefits":
            "Accident insurance for covered accidental death or disability. Published annual premium is Rs. 20, subject to revision.",

        "benefits_hindi":
            "बीमा नियमों के अनुसार दुर्घटना से मृत्यु या दिव्यांगता पर बीमा सुरक्षा। प्रकाशित वार्षिक प्रीमियम 20 रुपये है, जिसमें बदलाव संभव है।",

        "eligibility":
            "Eligible bank or post office account holders aged 18 to 70 who consent to premium deductions.",

        "eligibility_hindi":
            "18 से 70 वर्ष के पात्र बैंक या डाकघर खाताधारक जो प्रीमियम कटौती की सहमति देते हैं।",

        "application_steps": [
            "Contact a participating bank or post office.",
            "Complete PMSBY enrollment.",
            "Authorize premium auto-debit."
        ],

        "application_steps_hindi": [
            "संबंधित बैंक या डाकघर से संपर्क करें।",
            "सुरक्षा बीमा योजना का पंजीकरण पूरा करें।",
            "प्रीमियम की स्वतः कटौती अधिकृत करें।"
        ],

        "source_url":
            "https://www.financialservices.gov.in/pmsby"
    },


    "PM Surya Ghar Muft Bijli Yojana": {

        "benefits":
            "Published central subsidy rates: Rs. 30000 for 1 kW, Rs. 60000 for 2 kW and up to Rs. 78000 for 3 kW or above, subject to scheme conditions.",

        "benefits_hindi":
            "प्रकाशित केंद्रीय सब्सिडी दरें: 1 किलोवाट पर 30000 रुपये, 2 किलोवाट पर 60000 रुपये और 3 किलोवाट या अधिक पर अधिकतम 78000 रुपये। योजना की शर्तें लागू हैं।",

        "eligibility":
            "Indian households with a suitable roof, valid residential electricity connection and compliance with subsidy requirements.",

        "eligibility_hindi":
            "उपयुक्त छत और वैध घरेलू बिजली कनेक्शन वाले भारतीय परिवार जो सब्सिडी की शर्तें पूरी करते हैं।",

        "documents": [
            "Electricity consumer details",
            "Mobile number and email",
            "Bank account details",
            "Cancelled cheque at subsidy claim stage"
        ],

        "documents_hindi": [
            "बिजली उपभोक्ता का विवरण",
            "मोबाइल नंबर और ईमेल",
            "बैंक खाते का विवरण",
            "सब्सिडी दावा करते समय निरस्त चेक"
        ],

        "application_steps": [
            "Register on pmsuryaghar.gov.in.",
            "Select Uttar Pradesh and your DISCOM.",
            "Submit the rooftop solar application.",
            "Complete applicable feasibility requirements.",
            "Choose a registered installation vendor.",
            "Complete installation and net-meter process.",
            "Submit bank details for subsidy after approval."
        ],

        "application_steps_hindi": [
            "पीएम सूर्य घर पोर्टल पर पंजीकरण करें।",
            "उत्तर प्रदेश और बिजली वितरण कंपनी चुनें।",
            "रूफटॉप सोलर का आवेदन करें।",
            "लागू तकनीकी आवश्यकताएं पूरी करें।",
            "पंजीकृत सोलर विक्रेता चुनें।",
            "सोलर स्थापना और नेट मीटर की प्रक्रिया पूरी करें।",
            "स्वीकृति के बाद सब्सिडी के लिए बैंक विवरण जमा करें।"
        ],

        "source_url":
            "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2010757&lang=2&reg=3"
    },


    "CM KAMAL Yojana (Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana)": {

        "benefits":
            "Announced financial assistance of up to Rs. 20000 in two stages, including a second grant linked to loan approval. Business loans are subject to applicable conditions.",

        "benefits_hindi":
            "दो चरणों में 20000 रुपये तक की घोषित सहायता। दूसरी सहायता ऋण स्वीकृति से जुड़ी है। व्यवसाय ऋण पर लागू शर्तें प्रभावी होंगी।",

        "eligibility":
            "Reported eligibility includes UP resident women aged 18 to 60 as of January 1, 2027, registered in the UP electoral roll, with one eligible woman per family. Complete rules require confirmation.",

        "eligibility_hindi":
            "प्रकाशित जानकारी के अनुसार 1 जनवरी 2027 को 18 से 60 वर्ष की उत्तर प्रदेश निवासी महिला, जिसका नाम राज्य की मतदाता सूची में हो। एक परिवार से एक पात्र महिला। पूर्ण नियमों की पुष्टि आवश्यक है।",

        "documents": [
            "Aadhaar Card",
            "Uttar Pradesh Voter ID",
            "Other documents as specified by official guidelines"
        ],

        "documents_hindi": [
            "आधार कार्ड",
            "उत्तर प्रदेश मतदाता पहचान पत्र",
            "आधिकारिक निर्देशों के अनुसार अन्य दस्तावेज"
        ],

        "application_steps": [
            "Open cmkamal.up.gov.in.",
            "Select the new application option.",
            "Read the eligibility requirements.",
            "Complete official identity verification.",
            "Submit the required application details."
        ],

        "application_steps_hindi": [
            "cmkamal.up.gov.in वेबसाइट खोलें।",
            "नया आवेदन विकल्प चुनें।",
            "पात्रता संबंधी निर्देश पढ़ें।",
            "आधिकारिक पहचान सत्यापन पूरा करें।",
            "आवेदन का आवश्यक विवरण जमा करें।"
        ],

        "offline_application":
            "Application assistance through designated government centres, Gram Sachivalayas and CSCs as announced.",

        "offline_application_hindi":
            "घोषित व्यवस्था के अनुसार निर्धारित सरकारी केंद्रों, ग्राम सचिवालय और जन सेवा केंद्र से आवेदन सहायता।",

        "deadline":
            "Registration announced to begin on December 15, 2026. Closing date not confirmed.",

        "deadline_hindi":
            "पंजीकरण 15 दिसंबर 2026 से शुरू होने की घोषणा। अंतिम तिथि की पुष्टि नहीं हुई है।",

        "source_url":
            "https://cmkamal.up.gov.in/",

        "secondary_source":
            "https://indianexpress.com/article/cities/lucknow/up-cm-kamal-yojana-launched-benefits-eligibility-documents-11006473/"
    },


    "Swami Vivekananda Yuva Sashaktikaran Yojana (DigiShakti)": {

        "benefits":
            "Free tablet or smartphone distribution to eligible students according to institution verification and government allocation.",

        "benefits_hindi":
            "संस्थान सत्यापन और सरकारी आवंटन के अनुसार पात्र विद्यार्थियों को निःशुल्क टैबलेट या स्मार्टफोन।",

        "eligibility":
            "Students enrolled in covered education or training programmes in Uttar Pradesh, subject to institutional verification and scheme rules.",

        "eligibility_hindi":
            "उत्तर प्रदेश में योजना के अंतर्गत शामिल शिक्षा या प्रशिक्षण कार्यक्रमों में नामांकित विद्यार्थी। संस्थान सत्यापन और योजना के नियम लागू हैं।",

        "application_steps": [
            "Contact your college DigiShakti coordinator.",
            "Confirm that the institution has uploaded your student details.",
            "Open the official DigiShakti portal.",
            "Follow the applicable student verification process.",
            "Contact your institution for distribution information."
        ],

        "application_steps_hindi": [
            "अपने कॉलेज के डिजिशक्ति समन्वयक से संपर्क करें।",
            "सुनिश्चित करें कि संस्थान ने आपका विद्यार्थी विवरण अपलोड किया है।",
            "आधिकारिक डिजिशक्ति पोर्टल खोलें।",
            "लागू विद्यार्थी सत्यापन प्रक्रिया पूरी करें।",
            "वितरण की जानकारी के लिए संस्थान से संपर्क करें।"
        ],

        "offline_application":
            "Contact the nodal officer at your institution.",

        "offline_application_hindi":
            "अपने शिक्षण संस्थान के नोडल अधिकारी से संपर्क करें।",

        "deadline":
            "Distribution dates depend on institutional and government schedules.",

        "deadline_hindi":
            "वितरण की तारीख संस्थान और सरकारी कार्यक्रम पर निर्भर करती है।",

        "source_url":
            "https://digishakti.up.gov.in/"
    }

}


# ============ UPDATE DATABASE ============

def enrich_database():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            "schemes.json not found"
        )

    with DATA_PATH.open(
        encoding="utf-8-sig"
    ) as file:

        original = json.load(file)

    schemes = (
        original.get("schemes")
        if isinstance(original, dict)
        else original
    )

    if not isinstance(schemes, list):

        raise ValueError(
            "Invalid database format"
        )

    original_ids = [
        scheme["id"] for scheme in schemes
    ]

    updated = 0
    matched = set()

    for scheme in schemes:

        name = scheme.get("name", "")

        if name not in UPDATES:
            continue

        scheme.update(UPDATES[name])

        scheme["data_status"] = (
            "partially_enriched"
        )

        scheme["source_reviewed_on"] = (
            "2026-12-15"
        )

        # Do not falsely certify complete data.

        scheme["verification_required"] = True

        scheme["verification_note"] = (
            "Available details have been expanded. "
            "Current rules, missing fields and individual "
            "eligibility may require further verification."
        )

        matched.add(name)

        updated += 1

        print("UPDATED:", name)

    if not updated:

        print("No matching schemes found.")

        return

    if original_ids != [
        scheme["id"] for scheme in schemes
    ]:

        raise ValueError(
            "Scheme IDs changed unexpectedly"
        )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup = DATA_PATH.with_name(
        f"schemes_before_enrichment_{timestamp}.json"
    )

    shutil.copy2(DATA_PATH, backup)

    output = original

    temporary = DATA_PATH.with_suffix(
        ".json.tmp"
    )

    with temporary.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            ensure_ascii=False,
            indent=4
        )

    with temporary.open(
        encoding="utf-8"
    ) as file:

        checked = json.load(file)

    records = (
        checked["schemes"]
        if isinstance(checked, dict)
        else checked
    )

    if [
        scheme["id"] for scheme in records
    ] != original_ids:

        raise ValueError(
            "Database validation failed"
        )

    temporary.replace(DATA_PATH)

    for name in UPDATES.keys() - matched:

        print("NOT FOUND:", name)

    print("\n" + "=" * 50)

    print("TOTAL SCHEMES:", len(schemes))

    print("ENRICHED SCHEMES:", updated)

    print("BACKUP CREATED:", backup.name)

    print("EXTERNAL API CALLS: 0")

    print("DATABASE ENRICHMENT COMPLETE")

    print("=" * 50)


if __name__ == "__main__":

    enrich_database()