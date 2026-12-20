import json
import shutil
import unicodedata

from pathlib import Path
from datetime import datetime


# ============= DATABASE PATH =============

DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "schemes.json"
)

MSME = "https://msme1connect.up.gov.in/scheme/up-scheme"

BOCW = "https://www.vidhanparishad.up.gov.in/question-answer"


# ============= 39 NEW GOVERNMENT SCHEMES =============
# Name | Hindi name | Category | Description |
# Hindi description | Search keywords | Source


ROWS = """Mukhyamantri Yuva Udyami Vikas Abhiyan (CM-YUVA)|मुख्यमंत्री युवा उद्यमी विकास अभियान|employment|Support for new youth-owned micro enterprises.|युवाओं के नए सूक्ष्म उद्यमों के लिए सहायता।|cm yuva,young entrepreneur,startup loan,युवा उद्यमी,स्वरोजगार|https://msme1connect.up.gov.in/scheme-list/mukhyamantri-yuva-udyami-vikas-abhiyan
Mukhyamantri Yuva Swarojgar Yojana|मुख्यमंत्री युवा स्वरोजगार योजना|employment|Enterprise finance and margin-money assistance under state rules.|राज्य के नियमों के अनुसार उद्यम ऋण और मार्जिन मनी सहायता।|yuva swarojgar,self employment,युवा स्वरोजगार,व्यवसाय ऋण|https://msme1connect.up.gov.in/scheme-list/mukhyamantri-yuva-swarojgar-yojana
Vishwakarma Shram Samman Yojana 2.0|विश्वकर्मा श्रम सम्मान योजना 2.0|employment|Training and enterprise support for traditional artisans.|पारंपरिक कारीगरों के लिए प्रशिक्षण एवं उद्यम सहायता।|shram samman,artisan,tailor,carpenter,कारीगर,दर्जी,बढ़ई,श्रम सम्मान|https://msme1connect.up.gov.in/scheme-list/vishwakarma-shram-samman-yojana-2.0
ODOP Margin Money Scheme|एक जिला एक उत्पाद मार्जिन मनी योजना|employment|Margin-money support for qualifying ODOP enterprises.|पात्र ओडीओपी उद्यमों के लिए मार्जिन मनी सहायता।|odop margin money,product business,ओडीओपी ऋण,मार्जिन मनी|MSME
ODOP Marketing Development Assistance|एक जिला एक उत्पाद विपणन विकास सहायता योजना|employment|Marketing support for ODOP products.|ओडीओपी उत्पादों के विपणन में सहायता।|odop marketing,market support,ओडीओपी विपणन|MSME
CM KAMAL Yojana (Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana)|मुख्यमंत्री कर्मशील आत्मनिर्भर महिला लाभ योजना (सीएम कमल)|women|Financial support for eligible women in Uttar Pradesh for livelihood and enterprise activities.|उत्तर प्रदेश की पात्र महिलाओं को स्वरोजगार और उद्यमशीलता के लिए आर्थिक सहायता।|cm kamal,kamal yojana,kamal,कमल,कमल योजना,सीएम कमल,महिला स्वरोजगार|https://cmkamal.up.gov.in/
UP Training Scheme for SC ST|अनुसूचित जाति जनजाति प्रशिक्षण योजना|employment|Skills training for eligible SC and ST participants.|पात्र अनुसूचित जाति और जनजाति के लिए कौशल प्रशिक्षण।|sc st training,skill training,अनुसूचित जाति प्रशिक्षण,जनजाति प्रशिक्षण|MSME
UP Training Scheme for OBC|अन्य पिछड़ा वर्ग प्रशिक्षण योजना|employment|Skills training for eligible OBC participants.|पात्र अन्य पिछड़ा वर्ग के लिए कौशल प्रशिक्षण।|obc training,skill training,पिछड़ा वर्ग प्रशिक्षण|MSME
Hastshilp Kaushal Vikas Training Scheme|हस्तशिल्प कौशल विकास प्रशिक्षण योजना|employment|Skills training for handicraft workers.|हस्तशिल्प कारीगरों के लिए कौशल प्रशिक्षण।|handicraft training,artisan,हस्तशिल्प प्रशिक्षण|MSME
UP Micro and Small Industries Technical Upgradation Scheme|उत्तर प्रदेश सूक्ष्म एवं लघु उद्योग तकनीकी उन्नयन योजना|employment|Technology improvement support for qualifying small industries.|पात्र लघु उद्योगों के तकनीकी उन्नयन में सहायता।|technical upgradation,msme,तकनीकी उन्नयन,लघु उद्योग|MSME
Mukhyamantri Sookshm Udyamee Durghatana Beema Yojana|मुख्यमंत्री सूक्ष्म उद्यमी दुर्घटना बीमा योजना|insurance|Accident insurance support for eligible micro entrepreneurs.|पात्र सूक्ष्म उद्यमियों के लिए दुर्घटना बीमा सहायता।|micro entrepreneur accident insurance,उद्यमी दुर्घटना बीमा|MSME
Chief Minister Handicrafts Pension Scheme|मुख्यमंत्री हस्तशिल्प पेंशन योजना|pension|Pension support for qualifying handicraft artisans.|पात्र हस्तशिल्प कारीगरों के लिए पेंशन सहायता।|handicraft pension,artisan pension,हस्तशिल्प पेंशन|MSME
Nandini Krishak Samriddhi Yojana|नन्दिनी कृषक समृद्धि योजना|farmer|Dairy unit development support under Nand Baba Milk Mission.|नन्द बाबा दुग्ध मिशन के अंतर्गत डेयरी इकाई सहायता।|nandini,dairy,cow,milk,नन्दिनी,नंदिनी,डेयरी,दूध,पशुपालन|https://nandbabadugdhmission.up.gov.in/Nandani-Krishak-Samridhi-Yojna.php
Mini Nandini Krishak Samriddhi Yojana|मिनी नन्दिनी कृषक समृद्धि योजना|farmer|Financial support for qualifying smaller dairy units.|पात्र छोटी डेयरी इकाइयों के लिए वित्तीय सहायता।|mini nandini,dairy,मिनी नंदिनी,डेयरी|https://www.nandbabadugdhmission.up.gov.in/mini_nandini.php
Mukhyamantri Swadeshi Gau Samvardhan Yojana|मुख्यमंत्री स्वदेशी गौ संवर्धन योजना|farmer|Support for purchasing eligible indigenous dairy cattle.|पात्र देशी दुधारू गाय खरीदने में सहायता।|swadeshi gau,cow subsidy,dairy,देशी गाय,गौ संवर्धन,ਪਸ਼ੂ ਪਾਲਣ|https://nandbabadugdhmission.up.gov.in/Mu-Swadeshi-Gau%20-Samvardhan-Yojna.php
Mukhyamantri Pragatisheel Pashupalak Protsahan Yojana|मुख्यमंत्री प्रगतिशील पशुपालक प्रोत्साहन योजना|farmer|Incentives tied to specified milk productivity standards.|निर्धारित दूध उत्पादकता मानकों के अनुसार प्रोत्साहन।|pashupalak,milk yield,dairy,पशुपालक,दूध उत्पादन|https://www.nandbabadugdhmission.up.gov.in/Mu-Pragatisheel-Protsahan-Yojna.php
Mukhyamantri Krishak Durghatna Kalyan Yojana|मुख्यमंत्री कृषक दुर्घटना कल्याण योजना|farmer|Accident-related welfare assistance for eligible farming families.|पात्र कृषक परिवारों के लिए दुर्घटना संबंधी कल्याण सहायता।|krishak durghatna,farmer accident,कृषक दुर्घटना,किसान दुर्घटना|https://bor.up.gov.in/KAS/
UP BOCW Matritva Shishu Evam Balika Madad Yojana|मातृत्व शिशु एवं बालिका मदद योजना|women|Maternity and child welfare support for qualifying construction worker families.|पात्र निर्माण श्रमिक परिवारों के लिए मातृत्व एवं बाल कल्याण सहायता।|construction worker maternity,baby support,श्रमिक मातृत्व,शिशु मदद|BOCW
UP BOCW Sant Ravidas Shiksha Protsahan Yojana|संत रविदास शिक्षा प्रोत्साहन योजना|student|Education incentives for children of eligible registered construction workers.|पात्र पंजीकृत निर्माण श्रमिकों के बच्चों के लिए शिक्षा प्रोत्साहन।|ravidas scholarship,worker children,रविदास शिक्षा,मजदूर बच्चे,छात्रवृत्ति|BOCW
UP BOCW Atal Awasiya Vidyalaya Yojana|अटल आवासीय विद्यालय योजना|student|Residential schooling support for qualifying children.|पात्र बच्चों के लिए आवासीय विद्यालय की सुविधा।|atal school,residential school,अटल विद्यालय,आवासीय विद्यालय|BOCW
UP BOCW Kanya Vivah Sahayata Yojana|निर्माण श्रमिक कन्या विवाह सहायता योजना|women|Marriage-related aid for eligible construction worker families.|पात्र निर्माण श्रमिक परिवारों के लिए कन्या विवाह सहायता।|worker daughter marriage,labour marriage,श्रमिक विवाह,मजदूर बेटी,कन्या विवाह|BOCW
UP BOCW Gambhir Bimari Sahayata Yojana|निर्माण कामगार गंभीर बीमारी सहायता योजना|health|Serious illness assistance under construction worker welfare rules.|निर्माण कामगार कल्याण नियमों के अनुसार गंभीर बीमारी सहायता।|worker serious illness,medical assistance,कामगार बीमारी,गंभीर बीमारी|BOCW
UP BOCW Mahatma Gandhi Pension Yojana|निर्माण श्रमिक महात्मा गांधी पेंशन योजना|pension|Pension assistance for qualifying registered construction workers.|पात्र पंजीकृत निर्माण श्रमिकों के लिए पेंशन सहायता।|construction worker pension,labour pension,मजदूर पेंशन,गांधी पेंशन|BOCW
UP BOCW Death and Disability Assistance|निर्माण कामगार मृत्यु एवं दिव्यांगता सहायता योजना|disability|Death or disability assistance under worker welfare rules.|श्रमिक कल्याण नियमों के अनुसार मृत्यु या दिव्यांगता सहायता।|worker death,worker disability,श्रमिक मृत्यु,कामगार दिव्यांगता|BOCW
UP BOCW Skill Development Technical Upgradation and Certification|निर्माण श्रमिक कौशल विकास तकनीकी उन्नयन एवं प्रमाणन योजना|employment|Training and certification for qualifying construction workers.|पात्र निर्माण श्रमिकों के लिए प्रशिक्षण और प्रमाणन।|construction worker training,श्रमिक कौशल,कामगार प्रशिक्षण|BOCW
UP Interfaith Marriage Incentive Scheme|उत्तर प्रदेश अन्तर्धार्मिक विवाह प्रोत्साहन योजना|social_welfare|Incentive for qualifying interfaith married couples.|पात्र अंतर्धार्मिक विवाहित दंपतियों के लिए प्रोत्साहन।|interfaith marriage,अंतर्धार्मिक विवाह,अन्तर्धार्मिक विवाह|https://integration.up.gov.in/Interfaith-Marriage-Incentive-Scheme.aspx
UP Artificial Limbs and Assistive Devices Scheme|उत्तर प्रदेश कृत्रिम अंग एवं सहायक उपकरण योजना|disability|Assistive devices for eligible people with certified disabilities.|पात्र प्रमाणित दिव्यांगजनों के लिए सहायक उपकरण।|artificial limb,wheelchair,hearing aid,कृत्रिम अंग,व्हीलचेयर,सहायक उपकरण|https://hamirpur.nic.in/hi/handicap-welfare-department/
ADIP Scheme|दिव्यांगजनों को सहायक उपकरण प्रदान करने की एडीआईपी योजना|disability|Aids and appliances for eligible persons with disabilities.|पात्र दिव्यांगजनों को सहायक उपकरण उपलब्ध कराने की योजना।|adip,assistive devices,wheelchair,दिव्यांग उपकरण,कृत्रिम अंग|https://depwd.gov.in/en/adip/
UP OBC Shadi Anudan|उत्तर प्रदेश पिछड़ा वर्ग शादी अनुदान योजना|women|Marriage grant for eligible OBC families.|पात्र पिछड़ा वर्ग परिवारों के लिए शादी अनुदान।|shadi anudan,obc marriage,शादी अनुदान,पिछड़ा वर्ग विवाह|https://meerut.nic.in/shadi-anudan-for-other-backward-classes-by-backward-class-welfare-department/
PM KUSUM|प्रधानमंत्री किसान ऊर्जा सुरक्षा एवं उत्थान महाभियान|farmer|Solar-powered agricultural irrigation and related energy support.|कृषि सिंचाई के लिए सौर ऊर्जा और संबंधित सहायता।|pm kusum,solar pump,irrigation,कुसुम,सोलर पंप,सिंचाई,ਸਿੰਚਾਈ|https://pmkusum.up.gov.in/
Kisan Credit Card|किसान क्रेडिट कार्ड|farmer|Institutional credit for eligible agricultural and allied activities.|पात्र कृषि एवं संबंधित कार्यों के लिए बैंक ऋण।|kcc,farm loan,crop loan,किसान क्रेडिट कार्ड,खेती ऋण,ਕਿਸਾਨ ਕਰਜ਼ਾ|https://fasalrin.gov.in/eligibility
PM Kisan Maandhan Yojana|प्रधानमंत्री किसान मानधन योजना|pension|Contribution-based retirement security for qualifying farmers.|पात्र किसानों के लिए अंशदान आधारित वृद्धावस्था सुरक्षा।|kisan maandhan,farmer pension,किसान मानधन,किसान पेंशन|https://www.pib.gov.in/PressReleasePage.aspx?PRID=2042244&lang=1&reg=3
PM Matsya Sampada Yojana|प्रधानमंत्री मत्स्य संपदा योजना|farmer|Fisheries development and component-specific assistance.|मत्स्य क्षेत्र का विकास और घटक आधारित सहायता।|pmmsy,fish farming,fisheries,मछली पालन,मत्स्य संपदा|https://pmmsy.dof.gov.in/
PM Matsya Kisan Samridhi Sah Yojana|प्रधानमंत्री मत्स्य किसान समृद्धि सह योजना|farmer|Formalisation, finance and eligible fisheries enterprise support.|मत्स्य क्षेत्र में औपचारिक पंजीकरण, वित्त और पात्र उद्यमों की सहायता।|pm mkssy,fish insurance,मत्स्य किसान,मछली बीमा|https://www.pmindia.gov.in/en/news_updates/cabinet-approves-pradhan-mantri-matsya-kisan-samridhi-sah-yojana-pm-mkssy-a-central-sector-sub-scheme-under-the-pradhan-mantri-matsya-sampada-for-the-fisheries-sector-micro-and-small-enterprises/
National Means cum Merit Scholarship Scheme|राष्ट्रीय साधन सह मेधा छात्रवृत्ति योजना|student|Scholarships to help qualifying school students continue secondary education.|पात्र स्कूली विद्यार्थियों को माध्यमिक शिक्षा जारी रखने के लिए छात्रवृत्ति।|nmmss,nmms,school scholarship,मेधा छात्रवृत्ति,स्कूल छात्रवृत्ति|https://www.india.gov.in/category/education-learning/subcategory/school-education/details/national-means-cum-merit-scholarship-scheme
PM POSHAN|प्रधानमंत्री पोषण शक्ति निर्माण योजना|food|Cooked school meals for eligible pupils.|पात्र स्कूली बच्चों के लिए पका हुआ भोजन।|pm poshan,mid day meal,school meal,मध्याह्न भोजन,स्कूल भोजन|https://www.pib.gov.in/PressReleasePage.aspx?PRID=2290055&lang=1&reg=3
National Career Service|राष्ट्रीय करियर सेवा|employment|Job search, career guidance and employment services.|नौकरी खोज, करियर मार्गदर्शन और रोजगार सेवाएं।|ncs,job search,career guidance,नौकरी,रोजगार मेला,ਨੌਕਰੀ|https://ncs.gov.in/
Deendayal Antyodaya Yojana National Rural Livelihoods Mission|दीनदयाल अंत्योदय योजना राष्ट्रीय ग्रामीण आजीविका मिशन|employment|Rural livelihood support through community institutions.|सामुदायिक संस्थाओं के माध्यम से ग्रामीण आजीविका सहायता।|day nrlm,shg,self help group,स्वयं सहायता समूह,आजीविका,महिला समूह|https://www.pib.gov.in/PressReleasePage.aspx?PRID=2294301&lang=2&reg=48
Swami Vivekananda Yuva Sashaktikaran Yojana (DigiShakti)|स्वामी विवेकानंद युवा सशक्तीकरण योजना (डिजिशक्ति)|student|Free tablets or smartphones for eligible students under the Uttar Pradesh device distribution programme.|उत्तर प्रदेश की योजना के अंतर्गत पात्र विद्यार्थियों को निःशुल्क टैबलेट या स्मार्टफोन वितरण।|digishakti,tablet,free tablet,tablet yojana,smartphone,free smartphone,swami vivekananda,टैबलेट,टेबलेट,टेबलेट योजना,टैबलेट योजना,फ्री टैबलेट,स्मार्टफोन,डिजिशक्ति,विवेकानंद,ਟੈਬਲੇਟ|https://digishakti.up.gov.in/"""


# ============= SPECIAL SCHEME INFORMATION =============

DETAILS = {

    "CM KAMAL Yojana (Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana)": {

        "eligibility":
            "Eligible women residents of Uttar Pradesh. Detailed eligibility requires verification.",

        "eligibility_hindi":
            "उत्तर प्रदेश की पात्र निवासी महिलाएं। विस्तृत पात्रता की पुष्टि आवश्यक है।",

        "application_steps": [
            "Open the official CM KAMAL portal.",
            "Read the current eligibility conditions.",
            "Follow the official application instructions."
        ],

        "application_steps_hindi": [
            "आधिकारिक सीएम कमल पोर्टल खोलें।",
            "वर्तमान पात्रता की शर्तें पढ़ें।",
            "आधिकारिक आवेदन निर्देशों का पालन करें।"
        ]

    },

    "Swami Vivekananda Yuva Sashaktikaran Yojana (DigiShakti)": {

        "eligibility":
            "Students covered by the Uttar Pradesh programme and verified through participating institutions, subject to government rules and allocation.",

        "eligibility_hindi":
            "उत्तर प्रदेश की योजना में शामिल और संबंधित शिक्षण संस्थान द्वारा सत्यापित विद्यार्थी। सरकारी नियम एवं आवंटन लागू हैं।",

        "application_steps": [
            "Contact your college or institution.",
            "Contact the DigiShakti coordinator.",
            "Follow the institution's verification process.",
            "Check the official DigiShakti portal."
        ],

        "application_steps_hindi": [
            "अपने कॉलेज या शिक्षण संस्थान से संपर्क करें।",
            "डिजिशक्ति समन्वयक से संपर्क करें।",
            "संस्थान की सत्यापन प्रक्रिया पूरी करें।",
            "आधिकारिक डिजिशक्ति पोर्टल देखें।"
        ]

    },

    "Mukhyamantri Yuva Udyami Vikas Abhiyan (CM-YUVA)": {

        "eligibility":
            "UP residents aged 21 to 40, subject to training and other scheme requirements.",

        "eligibility_hindi":
            "21 से 40 वर्ष के उत्तर प्रदेश निवासी। प्रशिक्षण और अन्य योजना शर्तें लागू हैं।"

    },

    "National Career Service": {

        "record_type": "service",

        "eligibility":
            "Job seekers and other eligible users can register.",

        "eligibility_hindi":
            "नौकरी खोजने वाले और अन्य पात्र उपयोगकर्ता पंजीकरण कर सकते हैं।",

        "application_steps": [
            "Open the NCS portal.",
            "Register as a job seeker.",
            "Complete your profile.",
            "Search for available jobs."
        ],

        "application_steps_hindi": [
            "एनसीएस पोर्टल खोलें।",
            "नौकरी खोजने वाले के रूप में पंजीकरण करें।",
            "अपनी प्रोफाइल पूरी करें।",
            "उपलब्ध नौकरियां खोजें।"
        ]

    }

}


# ============= NORMALIZE SCHEME NAMES =============

def canonical(text):

    text = unicodedata.normalize(
        "NFKC",
        str(text or "")
    ).casefold()

    return "".join(

        ch for ch in text

        if ch.isalnum()
        or unicodedata.category(ch).startswith("M")

    )


# ============= GENERATE NEW SCHEME RECORDS =============

def create_new_schemes():

    new_schemes = []

    for row in ROWS.strip().splitlines():

        (
            name,
            name_hindi,
            category,
            description,
            description_hindi,
            keywords,
            website
        ) = row.split("|")

        website = {

            "MSME": MSME,

            "BOCW": BOCW

        }.get(website, website)

        scheme = {

            "name": name,

            "name_hindi": name_hindi,

            "category": category,

            "description": description,

            "description_hindi": description_hindi,

            "benefits": description,

            "benefits_hindi": description_hindi,

            "eligibility":
                "Detailed eligibility has not yet been verified. Check the government source. Do not assume eligibility from category alone.",

            "eligibility_hindi":
                "विस्तृत पात्रता अभी सत्यापित नहीं है। सरकारी स्रोत से पुष्टि करें।",

            "documents": [],

            "documents_hindi": [],

            "application_steps": [],

            "application_steps_hindi": [],

            "keywords": [

                keyword.strip()

                for keyword in keywords.split(",")

                if keyword.strip()
            ],

            "official_website": website,

            "source_url": website,

            "record_type": "scheme",

            "coverage": "Uttar Pradesh / applicable central programme",

            "verification_required": True,

            "documents_verified": False,

            "eligibility_verified": False,

            "application_status": "not_verified",

            "data_status": "discovery_level",

            "verification_note":
                "Current eligibility, benefits, documents and application availability require verification. Empty document lists mean information is missing, not that no documents are required."

        }

        scheme.update(
            DETAILS.get(name, {})
        )

        new_schemes.append(scheme)

    if len(new_schemes) != 39:

        raise ValueError(
            "Expected exactly 39 new scheme records."
        )

    return new_schemes


# ============= LOAD EXISTING DATABASE =============

def load_existing_schemes():

    if not DATA_PATH.exists():

        raise FileNotFoundError(
            "schemes.json not found inside backend/data/"
        )

    with DATA_PATH.open(
        "r",
        encoding="utf-8-sig"
    ) as file:

        original = json.load(file)

    if isinstance(original, dict):

        schemes = original.get("schemes")

    else:

        schemes = original

    if not isinstance(schemes, list):

        raise ValueError(
            "Invalid schemes.json format"
        )

    if any(
        not isinstance(s, dict)
        or not s.get("name")
        or s.get("id") is None
        for s in schemes
    ):

        raise ValueError(
            "Invalid existing scheme record."
        )

    ids = [
        str(s["id"]) for s in schemes
    ]

    if len(ids) != len(set(ids)):

        raise ValueError(
            "Duplicate existing scheme IDs."
        )

    return original, schemes


# ============= CREATE BACKUP =============

def create_backup():

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_path = DATA_PATH.with_name(

        f"schemes_backup_{timestamp}.json"

    )

    shutil.copy2(
        DATA_PATH,
        backup_path
    )

    return backup_path


# ============= EXPAND DATABASE =============

def expand_database():

    original, existing = load_existing_schemes()

    original_count = len(existing)

    new_schemes = create_new_schemes()

    existing_names = {

        canonical(scheme.get(field, ""))

        for scheme in existing

        for field in ("name", "name_hindi")

    } - {""}

    next_id = max(

        (
            int(scheme["id"])

            for scheme in existing

            if str(scheme["id"]).isdigit()
        ),

        default=0

    ) + 1

    added_schemes = []

    for scheme in new_schemes:

        names = {

            canonical(scheme["name"]),

            canonical(scheme["name_hindi"])

        }

        if names & existing_names:

            print(
                "Already exists:",
                scheme["name"]
            )

            continue

        scheme["id"] = next_id

        next_id += 1

        added_schemes.append(scheme)

        existing_names.update(names)

        print(
            "ADDING:",
            scheme["name"]
        )

    if not added_schemes:

        print("Database already updated.")

        print("TOTAL RECORDS:", original_count)

        return

    backup = create_backup()

    combined = existing + added_schemes

    if isinstance(original, dict):

        output = dict(original)

        output["schemes"] = combined

    else:

        output = combined

    # Write to a temporary file first.

    temporary_path = DATA_PATH.with_suffix(
        ".json.tmp"
    )

    with temporary_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(

            output,

            file,

            ensure_ascii=False,

            indent=4

        )

    # Validate before replacing original.

    with temporary_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        checked = json.load(file)

    checked_records = (

        checked["schemes"]

        if isinstance(checked, dict)

        else checked

    )

    if checked_records[:original_count] != existing:

        raise ValueError(
            "Original data verification failed."
        )

    ids = [

        str(scheme["id"])

        for scheme in checked_records

    ]

    if len(ids) != len(set(ids)):

        raise ValueError(
            "Duplicate scheme IDs detected."
        )

    temporary_path.replace(DATA_PATH)

    print("\n" + "=" * 55)

    print("UP JANSAHAYAK DATABASE EXPANSION")

    print("=" * 55)

    print(
        "Original records preserved:",
        original_count
    )

    print(
        "New records added:",
        len(added_schemes)
    )

    print(
        "TOTAL RECORDS:",
        len(combined)
    )

    print(
        "BACKUP CREATED:",
        backup.name
    )

    print("EXTERNAL API CALLS: 0")

    print("DATABASE UPDATED SUCCESSFULLY")

    print("=" * 55)


# ============= START SCRIPT =============

if __name__ == "__main__":

    expand_database()