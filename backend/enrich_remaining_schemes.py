import json
import shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "schemes.json"

MSME = "https://msme1connect.up.gov.in/"
DAIRY = "https://nandbabadugdhmission.up.gov.in/"

UPDATES = {}


def add(sid, keywords, source, en, hi, eligibility_en,
        eligibility_hi, steps_en, steps_hi):

    UPDATES[str(sid)] = {
        "keywords": keywords,
        "fields": {
            "description": en,
            "description_hindi": hi,
            "benefits": en,
            "benefits_hindi": hi,
            "eligibility": eligibility_en,
            "eligibility_hindi": eligibility_hi,
            "application_steps": steps_en.split("|"),
            "application_steps_hindi": steps_hi.split("|"),
            "source_url": source,
            "verification_required": True,
            "eligibility_verified": False,
            "data_status": "partially_enriched"
        }
    }


# 25. ODOP TRAINING AND TOOLKIT

add(
    25, ["odop", "training"], MSME,

    "Skill development, technical training, entrepreneurship guidance and applicable toolkit assistance for district-specific ODOP artisans.",

    "जिले के ओडीओपी उत्पाद से जुड़े कारीगरों को कौशल प्रशिक्षण, उद्यमिता मार्गदर्शन और लागू टूलकिट सहायता।",

    "Eligible artisans associated with the district ODOP product. Age, residence and previous benefit conditions require verification.",

    "जिले के ओडीओपी उत्पाद से जुड़े पात्र कारीगर। आयु, निवास और पूर्व लाभ की शर्तें जांचें।",

    "Identify district ODOP product|Visit UP MSME portal|Register|Check documents|Submit application|Attend training after selection",

    "जिले का ओडीओपी उत्पाद पहचानें|एमएसएमई पोर्टल खोलें|पंजीकरण करें|दस्तावेज जांचें|आवेदन जमा करें|चयन के बाद प्रशिक्षण लें"
)


# 26. NATIONAL APPRENTICESHIP PROMOTION

add(
    26, ["apprenticeship"],
    "https://www.apprenticeshipindia.gov.in/",

    "Practical industry training, workplace experience and applicable apprenticeship stipend. Government stipend support under NAPS 2.0 is up to 25 percent of eligible stipend, capped at Rs. 1500 per month. Permanent employment is not guaranteed.",

    "उद्योग में व्यावहारिक प्रशिक्षण, कार्य अनुभव और लागू स्टाइपेंड। नैप्स 2.0 में सरकारी स्टाइपेंड योगदान पात्र राशि का 25 प्रतिशत तक, अधिकतम 1500 रुपये मासिक है। स्थायी नौकरी की गारंटी नहीं है।",

    "Age, education, technical qualification and trade-specific requirements apply.",

    "आयु, शिक्षा, तकनीकी योग्यता और संबंधित ट्रेड की शर्तें लागू हैं।",

    "Open Apprenticeship India|Register as candidate|Complete profile|Search vacancies|Apply|Complete apprenticeship contract",

    "अप्रेंटिसशिप इंडिया खोलें|अभ्यर्थी पंजीकरण करें|प्रोफाइल भरें|अवसर खोजें|आवेदन करें|प्रशिक्षण अनुबंध पूरा करें"
)


# 33. MUKHYAMANTRI YUVA SWAROJGAR

add(
    33, ["yuva", "swarojgar"], MSME,

    "Self-employment assistance through eligible industrial and service enterprise loans. Published project loan limits include Rs. 25 lakh for industry and Rs. 10 lakh for services, with applicable margin money assistance.",

    "उद्योग और सेवा व्यवसाय स्थापित करने के लिए स्वरोजगार ऋण सहायता। प्रकाशित ऋण सीमा उद्योग के लिए 25 लाख और सेवा क्षेत्र के लिए 10 लाख रुपये है। लागू मार्जिन मनी सहायता उपलब्ध हो सकती है।",

    "UP residents aged 18 to 40 with high school or equivalent qualification, subject to current employment, previous benefit and loan default restrictions.",

    "उत्तर प्रदेश के 18 से 40 वर्ष के निवासी, हाईस्कूल या समकक्ष योग्यता सहित। रोजगार, पूर्व लाभ और ऋण डिफॉल्ट संबंधी नियम लागू हैं।",

    "Prepare business plan|Visit UP MSME portal|Register|Submit documents and project report|Complete district verification|Complete bank assessment",

    "व्यवसाय योजना बनाएं|एमएसएमई पोर्टल खोलें|पंजीकरण करें|दस्तावेज और परियोजना रिपोर्ट जमा करें|जिला सत्यापन कराएं|बैंक जांच पूरी करें"
)


# 34. VISHWAKARMA SHRAM SAMMAN

add(
    34, ["vishwakarma", "shram", "samman"], MSME,

    "Skill training, tools and applicable enterprise assistance for traditional artisans and covered technical occupations. Financial assistance depends on current scheme guidelines.",

    "पारंपरिक कारीगरों और शामिल तकनीकी व्यवसायों के लिए कौशल प्रशिक्षण, उपकरण और लागू उद्यम सहायता। आर्थिक सहायता वर्तमान योजना नियमों पर निर्भर है।",

    "Eligible artisans and workers engaged in notified trades. Residence, age, training and financing requirements must be verified.",

    "निर्धारित व्यवसायों से जुड़े पात्र कारीगर और श्रमिक। निवास, आयु, प्रशिक्षण और ऋण संबंधी शर्तें जांचें।",

    "Check covered trade|Contact district industries centre|Register on official portal|Submit required documents|Complete training|Apply for applicable assistance",

    "पात्र व्यवसाय जांचें|जिला उद्योग केंद्र जाएं|आधिकारिक पोर्टल पर पंजीकरण करें|दस्तावेज जमा करें|प्रशिक्षण पूरा करें|लागू सहायता के लिए आवेदन करें"
)


# 35. ODOP MARGIN MONEY

add(
    35, ["odop", "margin"], MSME,

    "Credit-linked margin money assistance for eligible enterprises producing district-specific ODOP products. Subsidy depends on project cost, applicable slabs and bank approval.",

    "जिले के ओडीओपी उत्पाद से जुड़े पात्र उद्यमों को ऋण आधारित मार्जिन मनी सहायता। सब्सिडी परियोजना लागत, लागू श्रेणी और बैंक स्वीकृति पर निर्भर है।",

    "Eligible entrepreneurs, artisans and enterprises connected with the designated ODOP product. Project and financing conditions apply.",

    "निर्धारित ओडीओपी उत्पाद से जुड़े पात्र उद्यमी, कारीगर और उद्यम। परियोजना और ऋण संबंधी शर्तें लागू हैं।",

    "Identify ODOP product|Prepare project report|Apply through MSME portal|Complete departmental verification|Complete bank assessment",

    "ओडीओपी उत्पाद पहचानें|परियोजना रिपोर्ट बनाएं|एमएसएमई पोर्टल से आवेदन करें|विभागीय सत्यापन पूरा करें|बैंक जांच पूरी करें"
)


# 36. ODOP MARKETING DEVELOPMENT

add(
    36, ["odop", "marketing"], MSME,

    "Marketing and exhibition assistance for eligible ODOP products, including applicable stall, travel and freight expense reimbursement.",

    "पात्र ओडीओपी उत्पादों के प्रचार और प्रदर्शनियों के लिए लागू स्टॉल, यात्रा और माल ढुलाई खर्च की प्रतिपूर्ति।",

    "Eligible artisans and enterprises associated with the district ODOP product. Event approval and previous assistance restrictions apply.",

    "जिले के ओडीओपी उत्पाद से जुड़े पात्र कारीगर और उद्यम। आयोजन स्वीकृति और पूर्व सहायता संबंधी नियम लागू हैं।",

    "Identify eligible exhibition|Check reimbursement rules|Apply for approval|Participate in event|Preserve receipts|Submit reimbursement claim",

    "पात्र प्रदर्शनी पहचानें|प्रतिपूर्ति नियम जांचें|स्वीकृति के लिए आवेदन करें|प्रदर्शनी में भाग लें|रसीद सुरक्षित रखें|प्रतिपूर्ति दावा जमा करें"
)


# 38. SC/ST TRAINING SCHEME

add(
    38, ["training", "sc", "st"], MSME,

    "Vocational and entrepreneurship training for eligible Scheduled Caste and Scheduled Tribe beneficiaries. Applicable training support depends on the notified programme.",

    "अनुसूचित जाति और अनुसूचित जनजाति के पात्र लाभार्थियों को व्यावसायिक और उद्यमिता प्रशिक्षण। सहायता अधिसूचित कार्यक्रम पर निर्भर है।",

    "Applicants belonging to eligible SC or ST categories and meeting applicable residence, age and training requirements.",

    "पात्र अनुसूचित जाति या जनजाति के आवेदक, जो निवास, आयु और प्रशिक्षण की शर्तें पूरी करते हों।",

    "Contact district industries centre|Check training notification|Register|Submit category and other required documents|Attend training after selection",

    "जिला उद्योग केंद्र जाएं|प्रशिक्षण सूचना जांचें|पंजीकरण करें|जाति और अन्य आवश्यक दस्तावेज जमा करें|चयन के बाद प्रशिक्षण लें"
)


# 39. OBC TRAINING SCHEME

add(
    39, ["training", "obc"], MSME,

    "Skill development and vocational training for eligible Other Backward Class applicants to improve employment and self-employment opportunities.",

    "अन्य पिछड़ा वर्ग के पात्र आवेदकों के लिए रोजगार और स्वरोजगार के अवसर बढ़ाने हेतु कौशल विकास और व्यावसायिक प्रशिक्षण।",

    "Eligible OBC applicants satisfying current departmental age, residence, category and training conditions.",

    "वर्तमान विभागीय आयु, निवास, जाति और प्रशिक्षण की शर्तें पूरी करने वाले पात्र अन्य पिछड़ा वर्ग के आवेदक।",

    "Visit district industries centre|Check available courses|Register|Submit required documents|Complete selection|Attend training",

    "जिला उद्योग केंद्र जाएं|उपलब्ध पाठ्यक्रम जांचें|पंजीकरण करें|दस्तावेज जमा करें|चयन प्रक्रिया पूरी करें|प्रशिक्षण लें"
)


# 40. HASTSHILP KAUSHAL VIKAS

add(
    40, ["hastshilp", "kaushal"], MSME,

    "Handicraft skill development, production technique improvement and applicable training support for artisans.",

    "हस्तशिल्प कारीगरों के लिए कौशल विकास, उत्पादन तकनीक सुधार और लागू प्रशिक्षण सहायता।",

    "Eligible handicraft artisans meeting current departmental training and selection requirements.",

    "वर्तमान विभागीय प्रशिक्षण और चयन की शर्तें पूरी करने वाले पात्र हस्तशिल्प कारीगर।",

    "Contact handicraft department|Identify training programme|Register|Submit artisan details|Complete verification|Attend training",

    "हस्तशिल्प विभाग से संपर्क करें|प्रशिक्षण कार्यक्रम पहचानें|पंजीकरण करें|कारीगर विवरण जमा करें|सत्यापन पूरा करें|प्रशिक्षण लें"
)


# 44. NANDINI KRISHAK SAMRIDDHI

add(
    44, ["nandini", "krishak"], DAIRY,

    "Financial assistance for establishing eligible dairy units with indigenous cattle. Subsidy, project size and beneficiary contribution depend on the current official notification.",

    "देशी नस्ल की गायों की पात्र डेयरी इकाई स्थापित करने के लिए आर्थिक सहायता। अनुदान, परियोजना आकार और लाभार्थी अंशदान वर्तमान आधिकारिक अधिसूचना पर निर्भर हैं।",

    "Eligible UP dairy entrepreneurs or livestock farmers meeting land, experience, infrastructure and project financing conditions.",

    "भूमि, अनुभव, आधारभूत सुविधाओं और परियोजना वित्त की शर्तें पूरी करने वाले पात्र उत्तर प्रदेश डेयरी उद्यमी या पशुपालक।",

    "Visit Nand Baba Milk Mission portal|Check current application round|Prepare dairy project|Submit required records|Complete departmental inspection|Wait for approval",

    "नन्द बाबा दुग्ध मिशन पोर्टल खोलें|वर्तमान आवेदन चरण जांचें|डेयरी परियोजना तैयार करें|आवश्यक रिकॉर्ड जमा करें|विभागीय निरीक्षण पूरा करें|स्वीकृति की प्रतीक्षा करें"
)


# 45. MINI NANDINI KRISHAK SAMRIDDHI

add(
    45, ["mini", "nandini"], DAIRY,

    "Applicable subsidy assistance for smaller indigenous cattle dairy units. The scheme supports dairy entrepreneurship and milk production.",

    "छोटी देशी गाय डेयरी इकाइयों के लिए लागू अनुदान सहायता। योजना डेयरी उद्यमिता और दुग्ध उत्पादन को बढ़ावा देती है।",

    "Eligible livestock farmers satisfying current residence, land, experience, cattle and project requirements.",

    "वर्तमान निवास, भूमि, अनुभव, पशु और परियोजना संबंधी शर्तें पूरी करने वाले पात्र पशुपालक।",

    "Check official notification|Prepare dairy unit proposal|Register during application window|Submit documents|Complete inspection|Receive assistance after approval",

    "आधिकारिक अधिसूचना जांचें|डेयरी इकाई प्रस्ताव बनाएं|आवेदन अवधि में पंजीकरण करें|दस्तावेज जमा करें|निरीक्षण पूरा करें|स्वीकृति के बाद सहायता प्राप्त करें"
)


# 46. SWADESHI GAU SAMVARDHAN

add(
    46, ["swadeshi", "gau"], DAIRY,

    "Applicable financial assistance for eligible purchase and maintenance of indigenous cattle under the notified dairy development programme.",

    "अधिसूचित डेयरी विकास कार्यक्रम के अंतर्गत पात्र देशी नस्ल की गायों की खरीद और पालन के लिए लागू आर्थिक सहायता।",

    "Eligible UP livestock farmers meeting current cattle breed, purchase, residence and beneficiary conditions.",

    "वर्तमान पशु नस्ल, खरीद, निवास और लाभार्थी संबंधी शर्तें पूरी करने वाले उत्तर प्रदेश के पात्र पशुपालक।",

    "Visit official dairy portal|Check approved cattle breeds|Check application availability|Submit required records|Complete verification|Follow approved purchase procedure",

    "आधिकारिक डेयरी पोर्टल खोलें|मान्य पशु नस्ल जांचें|आवेदन उपलब्धता जांचें|आवश्यक रिकॉर्ड जमा करें|सत्यापन पूरा करें|स्वीकृत खरीद प्रक्रिया अपनाएं"
)


# ==========================================
# DATABASE VALIDATION AND SAFE UPDATE
# ==========================================

def normalize(value):
    return " ".join(str(value or "").casefold().split())


def main():

    print("=" * 50)
    print("UP JANSAHAYAK KNOWLEDGE BASE PHASE 2")
    print("=" * 50)

    if not DATA.is_file():
        raise SystemExit("ERROR: schemes.json not found")

    original = json.loads(
        DATA.read_text(encoding="utf-8-sig")
    )

    schemes = (
        original.get("schemes")
        if isinstance(original, dict)
        else original
    )

    if not isinstance(schemes, list):
        raise SystemExit("ERROR: Invalid database format")

    records = {
        str(s.get("id")): s for s in schemes
    }

    expected_ids = {
        str(i) for i in range(1, 71)
    }

    if len(schemes) != 70 or set(records) != expected_ids:
        raise SystemExit("ERROR: Expected 70 unique schemes")

    for sid, update in UPDATES.items():

        name = normalize(records[sid].get("name"))

        if not all(k in name for k in update["keywords"]):

            raise SystemExit(
                f"SCHEME NAME MISMATCH: {sid}: {name}. "
                "No files changed."
            )

    backup_folder = ROOT / "backups"
    backup_folder.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup = backup_folder / (
        f"schemes_phase2_{timestamp}.json"
    )

    shutil.copy2(DATA, backup)

    print("BACKUP CREATED:", backup)

    for sid, update in UPDATES.items():

        scheme = records[sid]

        scheme.update(update["fields"])

        scheme["verification_note"] = (
            "Preliminary information. Verify current "
            "benefits, documents, eligibility and "
            "application availability from official sources."
        )

        if int(sid) in (44, 45, 46):

            scheme["offline_application"] = (
                "Contact the district Dairy Development "
                "Department or Chief Veterinary Officer."
            )

            scheme["offline_application_hindi"] = (
                "जिला दुग्ध विकास विभाग या मुख्य "
                "पशु चिकित्साधिकारी से संपर्क करें।"
            )

        elif int(sid) != 26:

            scheme["offline_application"] = (
                "Contact the District Industries Centre."
            )

            scheme["offline_application_hindi"] = (
                "जिला उद्योग केंद्र से संपर्क करें।"
            )

        else:

            scheme["offline_application"] = (
                "Contact a government ITI or "
                "apprenticeship advisory office."
            )

            scheme["offline_application_hindi"] = (
                "सरकारी आईटीआई या अप्रेंटिसशिप "
                "सलाह कार्यालय से संपर्क करें।"
            )

        print("UPDATED:", sid, scheme.get("name"))

    temp = DATA.with_suffix(".json.tmp")

    temp.write_text(
        json.dumps(
            original,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    verified = json.loads(
        temp.read_text(encoding="utf-8")
    )

    final_records = (
        verified["schemes"]
        if isinstance(verified, dict)
        else verified
    )

    if (
        len(final_records) != 70
        or {str(s["id"]) for s in final_records}
        != expected_ids
    ):

        temp.unlink(missing_ok=True)
        raise SystemExit("FINAL VALIDATION FAILED")

    temp.replace(DATA)

    enriched = sum(
        s.get("data_status") == "partially_enriched"
        for s in final_records
    )

    print("=" * 50)
    print("TOTAL SCHEMES:", len(final_records))
    print("UPDATED IN PHASE 2:", len(UPDATES))
    print("PARTIALLY ENRICHED:", enriched)
    print("REMAINING:", 70 - enriched)
    print("ALL ORIGINAL IDS PRESERVED")
    print("HINDI AND ENGLISH DATA UPDATED")
    print("EXTERNAL API CALLS: 0")
    print("KNOWLEDGE BASE PHASE 2 COMPLETE")
    print("=" * 50)


if __name__ == "__main__":
    main()