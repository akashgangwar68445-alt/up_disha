import json
import re
import shutil
from pathlib import Path
from datetime import datetime


# ==========================================
# UP JANSAHAYAK KNOWLEDGE BASE UPGRADE
# ==========================================

ROOT = Path(__file__).resolve().parent

DATA_PATH = ROOT / "data" / "schemes.json"

REVIEW_DATE = "2026-12-15"

UPDATES = {}


# ==========================================
# BILINGUAL SCHEME DATA BUILDER
# ==========================================

def add(
    scheme_id,
    expected_name,
    source,
    benefits,
    eligibility,
    steps=None,
    documents=None,
    offline=None,
    helpline=None,
    deadline=None,
    exclusions=None
):

    data = {}

    fields = {

        "benefits": benefits,

        "eligibility": eligibility,

        "application_steps": steps,

        "documents": documents,

        "offline_application": offline,

        "helpline": helpline,

        "deadline": deadline,

        "exclusions": exclusions
    }

    for field, pair in fields.items():

        if pair is not None:

            data[field] = pair[0]

            data[field + "_hindi"] = pair[1]

    UPDATES[str(scheme_id)] = {

        "expected_name": expected_name,

        "source": source,

        "data": data
    }


# ==========================================
# 4. PRADHAN MANTRI AWAS YOJANA
# ==========================================

add(

    4,

    "awas",

    "https://pmaymis.gov.in/PMAYMIS2_2024/faq.html",

    benefits=(

        "PMAY-U 2.0 supports eligible urban households through housing construction, purchase, affordable rental housing or applicable home loan subsidy. PMAY-G is a separate rural housing programme with different rules.",

        "पीएम आवास योजना शहरी 2.0 पात्र शहरी परिवारों को मकान निर्माण, खरीद, किफायती किराये के आवास या लागू गृह ऋण सब्सिडी में सहायता देती है। ग्रामीण आवास योजना के नियम अलग हैं।"
    ),

    eligibility=(

        "For PMAY-U 2.0, eligible urban families must not own a pucca house anywhere in India. EWS income is up to Rs. 3 lakh, LIG above Rs. 3 lakh and up to Rs. 6 lakh, and MIG above Rs. 6 lakh and up to Rs. 9 lakh annually. Other conditions apply. Rural eligibility must be assessed separately.",

        "शहरी योजना में परिवार के पास भारत में कहीं भी पक्का मकान नहीं होना चाहिए। ईडब्ल्यूएस की वार्षिक आय 3 लाख रुपये तक, एलआईजी की 3 से 6 लाख और एमआईजी की 6 से 9 लाख रुपये तक है। अन्य शर्तें लागू हैं। ग्रामीण पात्रता की अलग जांच होगी।"
    ),

    steps=(

        [
            "Identify whether the household is rural or urban.",
            "For urban housing, visit the PMAY-U 2.0 portal.",
            "Complete the eligibility check.",
            "Submit the relevant application and supporting documents.",
            "Wait for departmental verification.",
            "For rural housing, contact the Gram Panchayat."
        ],

        [
            "परिवार का ग्रामीण या शहरी क्षेत्र निर्धारित करें।",
            "शहरी आवास के लिए पीएम आवास शहरी 2.0 पोर्टल खोलें।",
            "पात्रता की जांच करें।",
            "आवेदन और आवश्यक दस्तावेज जमा करें।",
            "विभागीय सत्यापन पूरा होने दें।",
            "ग्रामीण आवास के लिए ग्राम पंचायत से संपर्क करें।"
        ]
    ),

    offline=(

        "Visit the concerned municipality or CSC for urban applications. Contact the Gram Panchayat for rural guidance.",

        "शहरी आवेदन के लिए नगर निकाय या जन सेवा केंद्र जाएं। ग्रामीण सहायता के लिए ग्राम पंचायत से संपर्क करें।"
    )
)


# ==========================================
# 7. PM FASAL BIMA YOJANA
# ==========================================

add(

    7,

    "fasal bima",

    "https://pmfby.gov.in/",

    benefits=(

        "Crop insurance protection against specified crop losses under the notified insurance policy. Premium, insured amount and claim conditions depend on the crop, season, district and notification.",

        "अधिसूचित बीमा पॉलिसी के अंतर्गत निर्धारित फसल नुकसान से आर्थिक सुरक्षा। प्रीमियम, बीमित राशि और दावा नियम फसल, मौसम, जिले तथा अधिसूचना पर निर्भर हैं।"
    ),

    eligibility=(

        "Farmers cultivating eligible notified crops in notified areas, subject to applicable cultivation evidence and enrollment conditions.",

        "अधिसूचित क्षेत्र में अधिसूचित फसल उगाने वाले किसान, जो खेती के प्रमाण और पंजीकरण की शर्तें पूरी करते हैं।"
    ),

    steps=(

        [
            "Open the PMFBY official portal.",
            "Select the farmer registration or insurance application service.",
            "Check the notified crop, district and season.",
            "Use the premium calculator.",
            "Complete the required enrollment.",
            "Keep the insurance application or policy details.",
            "Use official claim reporting services if crop damage occurs."
        ],

        [
            "पीएम फसल बीमा पोर्टल खोलें।",
            "किसान पंजीकरण या बीमा आवेदन सेवा चुनें।",
            "अधिसूचित फसल, जिला और मौसम जांचें।",
            "प्रीमियम कैलकुलेटर का उपयोग करें।",
            "आवश्यक पंजीकरण पूरा करें।",
            "बीमा आवेदन या पॉलिसी का विवरण सुरक्षित रखें।",
            "फसल नुकसान होने पर आधिकारिक दावा सेवा का उपयोग करें।"
        ]
    ),

    deadline=(

        "Enrollment and claim-reporting deadlines vary by crop, season and notification.",

        "पंजीकरण और नुकसान की सूचना देने की समय सीमा फसल, मौसम और अधिसूचना के अनुसार अलग होती है।"
    )
)


# ==========================================
# 8. PM VISHWAKARMA YOJANA
# ==========================================

add(

    8,

    "vishwakarma",

    "https://ncs.gov.in/pmVishwakarmaScheme",

    benefits=(

        [
            "Toolkit support up to Rs. 15,000.",
            "Training stipend of Rs. 500 per eligible training day.",
            "First enterprise loan up to Rs. 1 lakh.",
            "Second loan up to Rs. 2 lakh, subject to conditions.",
            "Concessional loan interest rate of 5 percent.",
            "Skill training, certification and marketing assistance."
        ],

        [
            "15,000 रुपये तक टूलकिट सहायता।",
            "पात्र प्रशिक्षण दिवस पर 500 रुपये का भत्ता।",
            "पहला व्यवसाय ऋण 1 लाख रुपये तक।",
            "शर्तों के अनुसार दूसरा ऋण 2 लाख रुपये तक।",
            "5 प्रतिशत रियायती ऋण ब्याज दर।",
            "कौशल प्रशिक्षण, प्रमाण पत्र और विपणन सहायता।"
        ]
    ),

    eligibility=(

        "Self-employed traditional artisans aged 18 or above working in one of the 18 notified trades. Only one eligible member per family. Prior loan and government employment restrictions apply.",

        "18 वर्ष या अधिक आयु के स्वरोजगार करने वाले पारंपरिक कारीगर, जो निर्धारित 18 व्यवसायों में कार्यरत हैं। एक परिवार से एक पात्र सदस्य। पूर्व ऋण और सरकारी नौकरी संबंधी प्रतिबंध लागू हैं।"
    ),

    documents=(

        [
            "Aadhaar Card",
            "Active mobile number",
            "Bank account details",
            "Ration card or applicable family verification details"
        ],

        [
            "आधार कार्ड",
            "सक्रिय मोबाइल नंबर",
            "बैंक खाते का विवरण",
            "राशन कार्ड या लागू पारिवारिक सत्यापन विवरण"
        ]
    ),

    steps=(

        [
            "Visit a Common Service Centre.",
            "Complete official identity authentication.",
            "Select the applicable traditional trade.",
            "Complete local and departmental verification.",
            "Receive the certificate after approval.",
            "Complete training and apply for available benefits."
        ],

        [
            "जन सेवा केंद्र जाएं।",
            "आधिकारिक पहचान सत्यापन पूरा करें।",
            "अपना पात्र पारंपरिक व्यवसाय चुनें।",
            "स्थानीय और विभागीय सत्यापन पूरा करें।",
            "स्वीकृति के बाद प्रमाण पत्र प्राप्त करें।",
            "प्रशिक्षण पूरा करके उपलब्ध लाभ के लिए आवेदन करें।"
        ]
    ),

    offline=(

        "Visit a CSC for registration assistance.",

        "पंजीकरण के लिए जन सेवा केंद्र जाएं।"
    )
)


# ==========================================
# 12. PM SVANIDHI
# ==========================================

add(

    12,

    "svanidhi",

    "https://ncs.gov.in/pmStreetVendorScheme",

    benefits=(

        [
            "First working capital loan up to Rs. 15,000.",
            "Second loan up to Rs. 25,000 after eligible repayment.",
            "Third loan up to Rs. 50,000 after eligible repayment.",
            "Interest subsidy of 7 percent for timely repayment.",
            "Eligible digital transaction incentives."
        ],

        [
            "पहला कार्यशील पूंजी ऋण 15,000 रुपये तक।",
            "पात्र पुनर्भुगतान के बाद दूसरा ऋण 25,000 रुपये तक।",
            "पात्र पुनर्भुगतान के बाद तीसरा ऋण 50,000 रुपये तक।",
            "समय पर ऋण चुकाने पर 7 प्रतिशत ब्याज सब्सिडी।",
            "पात्र डिजिटल लेनदेन पर प्रोत्साहन।"
        ]
    ),

    eligibility=(

        "Eligible street vendors with recognized vending status, such as a Certificate of Vending or Letter of Recommendation, subject to current scheme rules.",

        "वर्तमान योजना नियमों के अनुसार प्रमाणित रेहड़ी-पटरी विक्रेता, जिनके पास विक्रय प्रमाण पत्र या अनुशंसा पत्र जैसी मान्य पहचान हो।"
    ),

    documents=(

        [
            "Certificate of Vending or Letter of Recommendation, as applicable"
        ],

        [
            "लागू विक्रय प्रमाण पत्र या अनुशंसा पत्र"
        ]
    ),

    steps=(

        [
            "Contact the urban local body to verify vending status.",
            "Visit the PM SVANidhi portal.",
            "Submit the loan application.",
            "Complete lender verification.",
            "Repay the loan according to its terms to qualify for subsequent stages."
        ],

        [
            "विक्रेता स्थिति सत्यापन के लिए नगर निकाय से संपर्क करें।",
            "पीएम स्वनिधि पोर्टल खोलें।",
            "ऋण आवेदन जमा करें।",
            "ऋणदाता का सत्यापन पूरा करें।",
            "अगले चरण के लिए निर्धारित शर्तों के अनुसार ऋण चुकाएं।"
        ]
    ),

    deadline=(

        "The restructured lending programme is scheduled until March 31, 2030, subject to further government revisions.",

        "संशोधित ऋण कार्यक्रम 31 मार्च 2030 तक निर्धारित है। सरकारी संशोधन संभव हैं।"
    )
)


# ==========================================
# 13. PRADHAN MANTRI MUDRA YOJANA
# ==========================================

add(

    13,

    "mudra",

    "https://www.financialservices.gov.in/node/3467",

    benefits=(

        [
            "Shishu: loan up to Rs. 50,000.",
            "Kishore: above Rs. 50,000 and up to Rs. 5 lakh.",
            "Tarun: above Rs. 5 lakh and up to Rs. 10 lakh.",
            "Tarun Plus: above Rs. 10 lakh and up to Rs. 20 lakh.",
            "Tarun Plus requires successful repayment of an earlier Tarun loan."
        ],

        [
            "शिशु: 50,000 रुपये तक ऋण।",
            "किशोर: 50,000 से अधिक और 5 लाख रुपये तक।",
            "तरुण: 5 लाख से अधिक और 10 लाख रुपये तक।",
            "तरुण प्लस: 10 लाख से अधिक और 20 लाख रुपये तक।",
            "तरुण प्लस के लिए पूर्व तरुण ऋण का सफल पुनर्भुगतान आवश्यक है।"
        ]
    ),

    eligibility=(

        "Eligible micro-enterprises and entrepreneurs seeking business credit. Loan approval depends on business activity, lender assessment and scheme conditions.",

        "व्यवसाय ऋण चाहने वाले पात्र सूक्ष्म उद्यम और उद्यमी। ऋण स्वीकृति व्यवसाय, ऋणदाता की जांच और योजना नियमों पर निर्भर है।"
    ),

    steps=(

        [
            "Identify your business financing requirement.",
            "Select the appropriate MUDRA loan category.",
            "Contact a participating bank or financial institution.",
            "Prepare the business information and lender-required documents.",
            "Submit the loan application for assessment."
        ],

        [
            "व्यवसाय के लिए आवश्यक ऋण राशि निर्धारित करें।",
            "उपयुक्त मुद्रा ऋण श्रेणी चुनें।",
            "संबंधित बैंक या वित्तीय संस्था से संपर्क करें।",
            "व्यवसाय विवरण और ऋणदाता के आवश्यक दस्तावेज तैयार करें।",
            "ऋण जांच के लिए आवेदन जमा करें।"
        ]
    ),

    offline=(

        "Contact a participating bank or lending institution. This is a repayable loan, not a free cash grant.",

        "संबंधित बैंक या ऋणदाता से संपर्क करें। यह चुकाने वाला ऋण है, मुफ्त नकद अनुदान नहीं।"
    )
)


# ==========================================
# 14. PM EMPLOYMENT GENERATION PROGRAMME
# ==========================================

add(

    14,

    "employment generation",

    "https://www.common-pmegp.msme.gov.in/Home/FAQ",

    benefits=(

        "Credit-linked support for eligible new enterprises. Published project limits are Rs. 50 lakh for manufacturing and Rs. 20 lakh for service activities. Margin money subsidy generally ranges from 15 to 35 percent depending on category and location.",

        "पात्र नए उद्यमों के लिए ऋण आधारित सहायता। विनिर्माण परियोजना की प्रकाशित सीमा 50 लाख और सेवा परियोजना की 20 लाख रुपये है। श्रेणी और स्थान के अनुसार मार्जिन मनी सब्सिडी सामान्यतः 15 से 35 प्रतिशत होती है।"
    ),

    eligibility=(

        "Applicants establishing eligible new enterprises under applicable PMEGP guidelines. Education, project type, previous subsidy and bank appraisal conditions must be checked.",

        "लागू पीएमईजीपी दिशानिर्देशों के अनुसार पात्र नया उद्यम स्थापित करने वाले आवेदक। शिक्षा, परियोजना, पूर्व सब्सिडी और बैंक जांच की शर्तें सत्यापित करें।"
    ),

    steps=(

        [
            "Prepare a business project report.",
            "Open the official PMEGP application portal.",
            "Submit the applicable online application.",
            "Complete agency and bank appraisal.",
            "Complete applicable training and loan formalities."
        ],

        [
            "व्यवसाय परियोजना रिपोर्ट तैयार करें।",
            "आधिकारिक पीएमईजीपी आवेदन पोर्टल खोलें।",
            "लागू ऑनलाइन आवेदन जमा करें।",
            "एजेंसी और बैंक की जांच पूरी करें।",
            "लागू प्रशिक्षण और ऋण औपचारिकताएं पूरी करें।"
        ]
    )
)


# ==========================================
# 15. PM SHRAM YOGI MAANDHAN
# ==========================================

add(

    15,

    "shram yogi",

    "https://www.labour.gov.in/offerings/schemes-and-services/details/pm-sym-QTOzATMtQWa",

    benefits=(

        "Contributory pension of Rs. 3,000 per month after attaining 60 years of age, subject to regular contributions and scheme conditions. The government makes the applicable matching contribution.",

        "नियमित अंशदान और योजना की शर्तों के अनुसार 60 वर्ष की आयु के बाद 3,000 रुपये मासिक पेंशन। सरकार लागू समान अंशदान देती है।"
    ),

    eligibility=(

        "Unorganised workers aged 18 to 40 with monthly income up to Rs. 15,000. Applicable EPFO, ESIC, NPS and income-tax exclusions must be satisfied.",

        "18 से 40 वर्ष के असंगठित क्षेत्र के श्रमिक जिनकी मासिक आय 15,000 रुपये तक हो। ईपीएफओ, ईएसआईसी, एनपीएस और आयकर संबंधी अपात्रता नियम लागू हैं।"
    ),

    steps=(

        [
            "Check age and occupation eligibility.",
            "Visit a CSC for enrollment.",
            "Complete identity and bank account verification.",
            "Select the applicable age-based contribution.",
            "Maintain regular pension contributions."
        ],

        [
            "आयु और व्यवसाय पात्रता जांचें।",
            "पंजीकरण के लिए जन सेवा केंद्र जाएं।",
            "पहचान और बैंक खाता सत्यापन पूरा करें।",
            "आयु के अनुसार लागू अंशदान निर्धारित करें।",
            "नियमित पेंशन अंशदान जारी रखें।"
        ]
    )
)


# ==========================================
# 16. E-SHRAM REGISTRATION
# ==========================================

add(

    16,

    "shram",

    "https://eshram.gov.in/faqs",

    benefits=(

        "Free registration in the national database of unorganised workers and allocation of a permanent Universal Account Number. Registration facilitates access to applicable welfare services but does not guarantee a cash payment.",

        "असंगठित श्रमिकों के राष्ट्रीय डेटाबेस में मुफ्त पंजीकरण और स्थायी यूनिवर्सल अकाउंट नंबर। पंजीकरण लागू कल्याणकारी सेवाओं तक पहुंच में सहायता करता है, लेकिन नकद भुगतान की गारंटी नहीं देता।"
    ),

    eligibility=(

        "Unorganised workers aged 16 to 59, subject to other prescribed conditions. Income-tax payers are excluded.",

        "16 से 59 वर्ष के असंगठित श्रमिक, अन्य निर्धारित शर्तों के अधीन। आयकरदाता अपात्र हैं।"
    ),

    documents=(

        [
            "Aadhaar Card",
            "Aadhaar-linked mobile number for self-registration"
        ],

        [
            "आधार कार्ड",
            "स्वयं पंजीकरण के लिए आधार से जुड़ा मोबाइल नंबर"
        ]
    ),

    steps=(

        [
            "Visit eshram.gov.in.",
            "Select registration.",
            "Complete official identity verification.",
            "Enter occupation and other required information.",
            "Download the e-Shram card after registration."
        ],

        [
            "eshram.gov.in खोलें।",
            "पंजीकरण विकल्प चुनें।",
            "आधिकारिक पहचान सत्यापन पूरा करें।",
            "व्यवसाय और अन्य आवश्यक जानकारी भरें।",
            "पंजीकरण के बाद ई-श्रम कार्ड डाउनलोड करें।"
        ]
    ),

    offline=(

        "Visit a CSC or State Seva Kendra, including for biometric assistance when an Aadhaar-linked mobile is unavailable.",

        "जन सेवा केंद्र या राज्य सेवा केंद्र जाएं। आधार से जुड़ा मोबाइल उपलब्ध न होने पर बायोमेट्रिक सहायता ली जा सकती है।"
    ),

    helpline=(

        "14434 / 18008896811",

        "14434 / 18008896811"
    )
)


# ==========================================
# 19. PM JAN DHAN YOJANA
# ==========================================

add(

    19,

    "jan dhan",

    "https://www.pmjdy.gov.in/scheme-detail.aspx",

    benefits=(

        [
            "Basic savings account with no minimum balance requirement.",
            "Access to banking and remittance facilities.",
            "Overdraft up to Rs. 10,000 for eligible account holders.",
            "Access to applicable direct benefit transfers."
        ],

        [
            "बिना न्यूनतम बैलेंस की आवश्यकता वाला बचत खाता।",
            "बैंकिंग और धन हस्तांतरण की सुविधा।",
            "पात्र खाताधारकों को 10,000 रुपये तक ओवरड्राफ्ट।",
            "लागू प्रत्यक्ष लाभ हस्तांतरण की सुविधा।"
        ]
    ),

    eligibility=(

        "Eligible unbanked persons seeking a basic bank account. Bank KYC requirements apply. Overdraft eligibility is assessed separately.",

        "बैंक खाता न रखने वाले पात्र व्यक्ति। बैंक के केवाईसी नियम लागू हैं। ओवरड्राफ्ट पात्रता की अलग जांच होती है।"
    ),

    steps=(

        [
            "Visit a participating bank or banking correspondent.",
            "Request a PM Jan Dhan account.",
            "Complete bank-approved KYC.",
            "Complete account opening formalities."
        ],

        [
            "संबंधित बैंक या बैंक मित्र के पास जाएं।",
            "प्रधानमंत्री जनधन खाता खोलने का अनुरोध करें।",
            "बैंक द्वारा मान्य केवाईसी पूरी करें।",
            "खाता खोलने की औपचारिकताएं पूरी करें।"
        ]
    )
)


# ==========================================
# 20. SUKANYA SAMRIDDHI YOJANA
# ==========================================

add(

    20,

    "sukanya",

    "https://www.nsiindia.gov.in/InternalPage.aspx?Id_Pk=27",

    benefits=(

        "Government small savings account for a girl child. Annual deposits range from Rs. 250 to Rs. 1.5 lakh. The account normally matures after 21 years from opening. Interest rates are notified periodically.",

        "बालिका के लिए सरकारी छोटी बचत योजना। वार्षिक जमा राशि 250 रुपये से 1.5 लाख रुपये तक है। खाता सामान्यतः खोलने के 21 वर्ष बाद परिपक्व होता है। ब्याज दर समय-समय पर घोषित होती है।"
    ),

    eligibility=(

        "A parent or legal guardian can open the account for an eligible girl child below 10 years of age, subject to family and account rules.",

        "माता-पिता या कानूनी अभिभावक 10 वर्ष से कम आयु की पात्र बालिका के लिए खाता खोल सकते हैं। परिवार और खाते के अन्य नियम लागू हैं।"
    ),

    steps=(

        [
            "Visit an authorised bank or post office.",
            "Request the Sukanya Samriddhi account form.",
            "Complete the required child and guardian verification.",
            "Make the initial deposit.",
            "Continue deposits according to scheme rules."
        ],

        [
            "अधिकृत बैंक या डाकघर जाएं।",
            "सुकन्या समृद्धि खाता फॉर्म प्राप्त करें।",
            "बालिका और अभिभावक का आवश्यक सत्यापन पूरा करें।",
            "प्रारंभिक जमा राशि जमा करें।",
            "योजना के नियमों के अनुसार आगे की जमा राशि जमा करें।"
        ]
    )
)


# ==========================================
# 21. PM MATRU VANDANA YOJANA
# ==========================================

add(

    21,

    "matru vandana",

    "https://spniwcd.wcd.gov.in/pradhan-mantri-matru-vandana-yojna/faqs",

    benefits=(

        [
            "Rs. 5,000 for the eligible first living child in two installments.",
            "First installment of Rs. 3,000 after prescribed pregnancy-related conditions.",
            "Second installment of Rs. 2,000 after birth and required immunisation.",
            "Rs. 6,000 for an eligible second child when the child is a girl, subject to conditions."
        ],

        [
            "पात्र प्रथम जीवित बच्चे के लिए दो किस्तों में 5,000 रुपये।",
            "गर्भावस्था संबंधी निर्धारित शर्तों के बाद 3,000 रुपये की पहली किस्त।",
            "जन्म और आवश्यक टीकाकरण के बाद 2,000 रुपये की दूसरी किस्त।",
            "दूसरी संतान बालिका होने पर शर्तों के अनुसार 6,000 रुपये।"
        ]
    ),

    eligibility=(

        "Pregnant and lactating women meeting the notified beneficiary-category and maternity benefit conditions. Pregnancy, childbirth and immunisation requirements apply.",

        "अधिसूचित लाभार्थी श्रेणी और मातृत्व सहायता की शर्तें पूरी करने वाली गर्भवती और स्तनपान कराने वाली महिलाएं। गर्भावस्था, प्रसव और टीकाकरण की शर्तें लागू हैं।"
    ),

    steps=(

        [
            "Contact the local Anganwadi worker or ASHA.",
            "Check PMMVY beneficiary eligibility.",
            "Complete pregnancy registration.",
            "Submit applicable eligibility and health records.",
            "Complete birth and immunisation requirements for later payments."
        ],

        [
            "स्थानीय आंगनवाड़ी कार्यकर्ता या आशा से संपर्क करें।",
            "पीएम मातृ वंदना की पात्रता जांचें।",
            "गर्भावस्था का पंजीकरण पूरा करें।",
            "लागू पात्रता और स्वास्थ्य रिकॉर्ड जमा करें।",
            "आगे के भुगतान के लिए जन्म और टीकाकरण की शर्तें पूरी करें।"
        ]
    )
)


# ==========================================
# 22. JANANI SURAKSHA YOJANA
# ==========================================

add(

    22,

    "janani suraksha",

    "https://nhm.gov.in/nhm_live/index1.php?lang=1&level=3&lid=309&sublinkid=841",

    benefits=(

        "Under the published NHM rates applicable to Uttar Pradesh, eligible mothers receive Rs. 1,400 for rural institutional delivery or Rs. 1,000 for urban institutional delivery. ASHA incentives are separate.",

        "उत्तर प्रदेश में प्रकाशित राष्ट्रीय स्वास्थ्य मिशन की दरों के अनुसार पात्र माताओं को ग्रामीण संस्थागत प्रसव पर 1,400 रुपये और शहरी संस्थागत प्रसव पर 1,000 रुपये मिलते हैं। आशा प्रोत्साहन राशि अलग है।"
    ),

    eligibility=(

        "Pregnant women delivering at eligible government health facilities in Uttar Pradesh. Accredited private facility deliveries have additional eligibility conditions.",

        "उत्तर प्रदेश में पात्र सरकारी स्वास्थ्य संस्थानों में प्रसव कराने वाली गर्भवती महिलाएं। मान्यता प्राप्त निजी संस्थान में प्रसव के लिए अतिरिक्त पात्रता नियम लागू हैं।"
    ),

    steps=(

        [
            "Contact the local ASHA or ANM.",
            "Complete pregnancy registration.",
            "Identify an eligible health facility.",
            "Complete institutional delivery.",
            "Ask the health facility about benefit processing."
        ],

        [
            "स्थानीय आशा या एएनएम से संपर्क करें।",
            "गर्भावस्था पंजीकरण पूरा करें।",
            "पात्र स्वास्थ्य संस्थान चुनें।",
            "संस्थागत प्रसव कराएं।",
            "लाभ भुगतान प्रक्रिया की जानकारी स्वास्थ्य संस्थान से लें।"
        ]
    )
)


# ==========================================
# 23. UP NATIONAL FAMILY BENEFIT
# ==========================================

add(

    23,

    "family benefit",

    "https://saharanpur.nic.in/scheme/national-family-benefit-scheme/",

    benefits=(

        "One-time financial assistance for eligible low-income families following the death of their primary earning member. The published UP assistance is Rs. 30,000, subject to current departmental rules.",

        "परिवार के मुख्य कमाऊ सदस्य की मृत्यु के बाद पात्र निम्न आय वाले परिवार को एकमुश्त आर्थिक सहायता। उत्तर प्रदेश में प्रकाशित सहायता राशि 30,000 रुपये है, वर्तमान विभागीय नियमों के अधीन।"
    ),

    eligibility=(

        "Eligible economically disadvantaged families whose primary earning member died between the ages of 18 and 59. Applicable household income and other conditions require verification.",

        "आर्थिक रूप से कमजोर पात्र परिवार जिनके 18 से 59 वर्ष आयु वाले मुख्य कमाऊ सदस्य की मृत्यु हो गई हो। पारिवारिक आय और अन्य शर्तों की जांच आवश्यक है।"
    ),

    steps=(

        [
            "Contact the district Social Welfare Department.",
            "Check current family benefit eligibility.",
            "Prepare evidence of death, family relationship and income as required.",
            "Submit the prescribed application.",
            "Complete departmental verification."
        ],

        [
            "जिला समाज कल्याण विभाग से संपर्क करें।",
            "वर्तमान पारिवारिक लाभ पात्रता जांचें।",
            "आवश्यक मृत्यु, पारिवारिक संबंध और आय संबंधी प्रमाण तैयार करें।",
            "निर्धारित आवेदन जमा करें।",
            "विभागीय सत्यापन पूरा करें।"
        ]
    )
)


# ==========================================
# 24. ONE NATION ONE RATION CARD
# ==========================================

add(

    24,

    "one nation one ration",

    "https://dfpd.gov.in/faqs/en",

    benefits=(

        "Allows eligible NFSA ration card beneficiaries to access their entitled foodgrains at participating fair price shops across India without applying for a new ration card solely because of migration.",

        "पात्र राष्ट्रीय खाद्य सुरक्षा अधिनियम राशन कार्ड लाभार्थी देशभर की संबंधित उचित मूल्य दुकानों से अपना निर्धारित खाद्यान्न प्राप्त कर सकते हैं। केवल स्थान बदलने के कारण नया राशन कार्ड बनवाना आवश्यक नहीं है।"
    ),

    eligibility=(

        "Existing eligible NFSA ration card beneficiaries using the applicable portability authentication process.",

        "मौजूदा पात्र एनएफएसए राशन कार्ड लाभार्थी जो लागू पोर्टेबिलिटी सत्यापन प्रक्रिया पूरी करते हैं।"
    ),

    steps=(

        [
            "Locate a participating ePoS-enabled fair price shop.",
            "Provide the required ration card or identity reference directly to the dealer.",
            "Complete the applicable authentication.",
            "Collect the eligible foodgrain entitlement."
        ],

        [
            "ई-पॉस सुविधा वाली संबंधित उचित मूल्य दुकान खोजें।",
            "आवश्यक राशन कार्ड या पहचान विवरण सीधे दुकानदार को दें।",
            "लागू सत्यापन पूरा करें।",
            "पात्र खाद्यान्न प्राप्त करें।"
        ]
    )
)


# ==========================================
# 27. PM VIDYALAXMI
# ==========================================

add(

    27,

    "vidyalaxmi",

    "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2290079&lang=2&reg=48",

    benefits=(

        "Education loan support for eligible students in qualifying higher education institutions. Eligible students with annual family income up to Rs. 8 lakh can receive 3 percent interest subvention on loans up to Rs. 10 lakh during the applicable moratorium period, subject to scheme rules.",

        "पात्र उच्च शिक्षण संस्थानों के विद्यार्थियों के लिए शिक्षा ऋण सहायता। 8 लाख रुपये तक वार्षिक पारिवारिक आय वाले पात्र विद्यार्थियों को 10 लाख रुपये तक के ऋण पर लागू मोरेटोरियम अवधि में 3 प्रतिशत ब्याज सहायता मिल सकती है।"
    ),

    eligibility=(

        "Students admitted to qualifying higher education institutions under PM Vidyalaxmi conditions. Income and other scholarship or subsidy restrictions apply to interest subvention.",

        "पीएम विद्यालक्ष्मी के नियमों के अनुसार पात्र उच्च शिक्षण संस्थानों में प्रवेश प्राप्त विद्यार्थी। ब्याज सहायता के लिए आय और अन्य छात्रवृत्ति या सब्सिडी संबंधी प्रतिबंध लागू हैं।"
    ),

    steps=(

        [
            "Visit pmvidyalaxmi.co.in.",
            "Check whether your institution qualifies.",
            "Register on the education loan portal.",
            "Complete course and admission information.",
            "Submit the bank-required documents.",
            "Track the loan and applicable interest subsidy request."
        ],

        [
            "pmvidyalaxmi.co.in खोलें।",
            "अपने संस्थान की पात्रता जांचें।",
            "शिक्षा ऋण पोर्टल पर पंजीकरण करें।",
            "पाठ्यक्रम और प्रवेश विवरण भरें।",
            "बैंक द्वारा आवश्यक दस्तावेज जमा करें।",
            "ऋण और लागू ब्याज सहायता की स्थिति देखें।"
        ]
    )
)


# ==========================================
# 28. SOIL HEALTH CARD
# ==========================================

add(

    28,

    "soil health",

    "https://ies.gov.in/arthapedia/concept/soil-health-card-shc",

    benefits=(

        "Soil testing and an advisory report covering 12 soil parameters. Helps farmers understand soil fertility, nutrient requirements and appropriate fertiliser use. It is an agricultural advisory service, not a fixed cash benefit.",

        "मिट्टी के 12 मानकों की जांच और सलाह रिपोर्ट। किसानों को मिट्टी की उर्वरता, पोषक तत्वों और उचित खाद उपयोग की जानकारी मिलती है। यह कृषि सलाह सेवा है, निश्चित नकद सहायता नहीं।"
    ),

    eligibility=(

        "Farmers seeking soil testing under the applicable agricultural department arrangements.",

        "कृषि विभाग की लागू व्यवस्था के अंतर्गत मिट्टी की जांच कराने वाले किसान।"
    ),

    steps=(

        [
            "Contact the local Agriculture Department or soil testing facility.",
            "Arrange soil sample collection as instructed.",
            "Complete sample testing.",
            "Obtain the Soil Health Card.",
            "Use the nutrient recommendations with agricultural advice."
        ],

        [
            "स्थानीय कृषि विभाग या मिट्टी जांच केंद्र से संपर्क करें।",
            "निर्देशों के अनुसार मिट्टी का नमूना दें।",
            "नमूने की जांच पूरी कराएं।",
            "मृदा स्वास्थ्य कार्ड प्राप्त करें।",
            "कृषि सलाह के साथ पोषक तत्व संबंधी सुझाव अपनाएं।"
        ]
    )
)


# ==========================================
# 29. NATIONAL AGRICULTURE MARKET
# ==========================================

add(

    29,

    "enam",

    "https://www.enam.gov.in/web/stakeholders-Involved/farmers",

    benefits=(

        "Electronic agricultural market access through participating mandis, supporting price discovery, trading and applicable digital settlement facilities. No guaranteed selling price or fixed cash grant.",

        "संबंधित मंडियों के माध्यम से इलेक्ट्रॉनिक कृषि बाजार की सुविधा। मूल्य की जानकारी, व्यापार और लागू डिजिटल भुगतान में सहायता। निश्चित बिक्री मूल्य या नकद अनुदान की गारंटी नहीं है।"
    ),

    eligibility=(

        "Farmers registering to participate in eligible e-NAM mandi services under applicable rules.",

        "लागू नियमों के अनुसार ई-नाम मंडी सेवाओं के लिए पंजीकरण कराने वाले किसान।"
    ),

    steps=(

        [
            "Locate a participating e-NAM mandi.",
            "Register through the portal or mandi registration facility.",
            "Provide the required personal and bank information to the official service.",
            "Bring produce to the participating market as required.",
            "Follow the applicable trading and settlement procedure."
        ],

        [
            "संबंधित ई-नाम मंडी खोजें।",
            "पोर्टल या मंडी पंजीकरण केंद्र से पंजीकरण करें।",
            "आवश्यक व्यक्तिगत और बैंक विवरण आधिकारिक सेवा को दें।",
            "आवश्यकतानुसार उपज संबंधित मंडी में लाएं।",
            "लागू व्यापार और भुगतान प्रक्रिया पूरी करें।"
        ]
    )
)


# ==========================================
# 32. MUKHYAMANTRI YUVA UDYAMI VIKAS
# ==========================================

add(

    32,

    "yuva udyami",

    "https://msme1connect.up.gov.in/scheme-list/mukhyamantri-yuva-udyami-vikas-abhiyan",

    benefits=(

        [
            "First-phase business loan up to Rs. 5 lakh.",
            "Applicable 100 percent interest subsidy for four years.",
            "Collateral-free credit under scheme conditions.",
            "Entrepreneurship training and business guidance."
        ],

        [
            "प्रथम चरण में 5 लाख रुपये तक व्यवसाय ऋण।",
            "चार वर्षों तक लागू 100 प्रतिशत ब्याज सब्सिडी।",
            "योजना की शर्तों के अनुसार बिना गिरवी ऋण।",
            "उद्यमिता प्रशिक्षण और व्यवसाय मार्गदर्शन।"
        ]
    ),

    eligibility=(

        "Uttar Pradesh residents aged 21 to 40. Minimum Class 8 education or applicable recognised training qualification and other scheme conditions must be checked. Restrictions concerning other loan-subsidy schemes apply.",

        "उत्तर प्रदेश के 21 से 40 वर्ष आयु वाले निवासी। न्यूनतम कक्षा 8 या लागू मान्यता प्राप्त प्रशिक्षण योग्यता और अन्य शर्तें जांचें। अन्य ऋण सब्सिडी योजनाओं से जुड़े प्रतिबंध लागू हैं।"
    ),

    documents=(

        [
            "Identity proof",
            "Age proof",
            "Applicable training certificate",
            "Business project report"
        ],

        [
            "पहचान प्रमाण",
            "आयु प्रमाण",
            "लागू प्रशिक्षण प्रमाण पत्र",
            "व्यवसाय परियोजना रिपोर्ट"
        ]
    ),

    steps=(

        [
            "Visit the Uttar Pradesh MSME portal.",
            "Select the CM-YUVA scheme.",
            "Register or log in.",
            "Prepare and upload the required documents and project report.",
            "Submit the application for departmental and lender verification."
        ],

        [
            "उत्तर प्रदेश एमएसएमई पोर्टल खोलें।",
            "सीएम युवा योजना चुनें।",
            "पंजीकरण या लॉगिन करें।",
            "आवश्यक दस्तावेज और परियोजना रिपोर्ट अपलोड करें।",
            "विभागीय और ऋणदाता सत्यापन के लिए आवेदन जमा करें।"
        ]
    ),

    helpline=(

        "155343 - UP MSME assistance",

        "155343 - उत्तर प्रदेश एमएसएमई सहायता"
    )
)


# ==========================================
# 62. KISAN CREDIT CARD
# ==========================================

add(

    62,

    "kisan credit",

    "https://fasalrin.gov.in/eligibility",

    benefits=(

        "Access to bank credit for eligible agricultural cultivation and related requirements. Loan limits and applicable interest support depend on current banking and scheme rules. This is not the PM-KISAN cash assistance scheme.",

        "पात्र खेती और संबंधित आवश्यकताओं के लिए बैंक ऋण सुविधा। ऋण सीमा और ब्याज सहायता वर्तमान बैंकिंग तथा योजना नियमों पर निर्भर है। यह पीएम किसान की नकद सहायता योजना से अलग है।"
    ),

    eligibility=(

        "Eligible owner cultivators, tenant farmers, sharecroppers and applicable farmer groups, subject to lender and activity requirements.",

        "पात्र भूमिधारक किसान, किरायेदार किसान, बटाईदार और लागू किसान समूह। ऋणदाता और गतिविधि संबंधी नियम लागू हैं।"
    ),

    steps=(

        [
            "Contact a bank providing Kisan Credit Cards.",
            "Explain your agricultural activity and credit requirement.",
            "Submit the required identity and cultivation evidence.",
            "Complete bank credit assessment.",
            "Use sanctioned credit according to the loan terms."
        ],

        [
            "किसान क्रेडिट कार्ड देने वाले बैंक से संपर्क करें।",
            "अपनी कृषि गतिविधि और ऋण आवश्यकता बताएं।",
            "आवश्यक पहचान और खेती संबंधी प्रमाण जमा करें।",
            "बैंक की ऋण जांच पूरी करें।",
            "स्वीकृत ऋण का निर्धारित शर्तों के अनुसार उपयोग करें।"
        ]
    )
)


# ==========================================
# 63. PM KISAN MAANDHAN
# ==========================================

add(

    63,

    "kisan maandhan",

    "https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2309204&lang=1&reg=3",

    benefits=(

        "Minimum assured pension of Rs. 3,000 per month after attaining 60 years, subject to applicable contributions and enrollment conditions.",

        "लागू अंशदान और पंजीकरण शर्तों के अनुसार 60 वर्ष की आयु के बाद न्यूनतम 3,000 रुपये मासिक पेंशन।"
    ),

    eligibility=(

        "Eligible small and marginal farmers aged 18 to 40 with cultivable landholdings up to two hectares, subject to official land records and exclusion rules.",

        "18 से 40 वर्ष के पात्र लघु और सीमांत किसान जिनके पास दो हेक्टेयर तक खेती योग्य भूमि है। आधिकारिक भूमि रिकॉर्ड और अपात्रता नियम लागू हैं।"
    ),

    steps=(

        [
            "Check age and landholding eligibility.",
            "Contact the authorised pension enrollment facility or CSC.",
            "Complete official identity and land verification.",
            "Complete the prescribed pension contribution arrangements."
        ],

        [
            "आयु और भूमि संबंधी पात्रता जांचें।",
            "अधिकृत पेंशन पंजीकरण केंद्र या जन सेवा केंद्र जाएं।",
            "आधिकारिक पहचान और भूमि सत्यापन पूरा करें।",
            "निर्धारित पेंशन अंशदान की व्यवस्था पूरी करें।"
        ]
    )
)


# ==========================================
# 66. NATIONAL MEANS CUM MERIT SCHOLARSHIP
# ==========================================

add(

    66,

    "means cum merit",

    "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2330936&lang=1&reg=3",

    benefits=(

        "Scholarship of Rs. 12,000 per year for eligible students selected in Class IX, renewable through Classes X to XII under academic requirements.",

        "कक्षा 9 में चयनित पात्र विद्यार्थियों को 12,000 रुपये वार्षिक छात्रवृत्ति। शैक्षणिक शर्तों के अनुसार कक्षा 10 से 12 तक नवीनीकरण संभव है।"
    ),

    eligibility=(

        "Parental annual income up to Rs. 3.5 lakh. Students must meet eligible school conditions and qualify in the selection examination. Normally at least 55 percent marks in Class VII are required, with five percentage points relaxation for SC/ST candidates.",

        "माता-पिता की वार्षिक आय 3.5 लाख रुपये तक। पात्र विद्यालय और चयन परीक्षा की शर्तें पूरी करनी होंगी। सामान्यतः कक्षा 7 में कम से कम 55 प्रतिशत अंक आवश्यक हैं, अनुसूचित जाति और जनजाति के लिए 5 प्रतिशत अंक की छूट है।"
    ),

    steps=(

        [
            "Contact the school about the state selection examination.",
            "Complete the selection process.",
            "Register on the National Scholarship Portal.",
            "Complete One-Time Registration.",
            "Submit the scholarship or renewal application.",
            "Complete school and district verification."
        ],

        [
            "राज्य चयन परीक्षा के लिए विद्यालय से संपर्क करें।",
            "चयन प्रक्रिया पूरी करें।",
            "राष्ट्रीय छात्रवृत्ति पोर्टल पर पंजीकरण करें।",
            "वन टाइम रजिस्ट्रेशन पूरा करें।",
            "छात्रवृत्ति या नवीनीकरण आवेदन जमा करें।",
            "विद्यालय और जिला सत्यापन पूरा करें।"
        ]
    ),

    deadline=(

        "For academic year 2026-27, the published application deadline was November 15, 2026. It has passed. Future application dates require a new official notification.",

        "शैक्षणिक वर्ष 2026-27 की प्रकाशित आवेदन अंतिम तिथि 15 नवंबर 2026 थी, जो बीत चुकी है। आगे की आवेदन तिथियों के लिए नई आधिकारिक सूचना देखें।"
    )
)


# ==========================================
# 67. PM POSHAN
# ==========================================

add(

    67,

    "poshan",

    "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2290055&lang=1&reg=48",

    benefits=(

        "One cooked nutritious meal on school working days for eligible children. This is a school nutrition benefit rather than an individual cash scholarship.",

        "पात्र बच्चों को विद्यालय के कार्यदिवसों में एक पका हुआ पौष्टिक भोजन। यह विद्यालय पोषण सहायता है, व्यक्तिगत नकद छात्रवृत्ति नहीं।"
    ),

    eligibility=(

        "Eligible children in Bal Vatika and Classes I to VIII of government and government-aided schools.",

        "सरकारी और सरकारी सहायता प्राप्त विद्यालयों की बाल वाटिका तथा कक्षा 1 से 8 तक के पात्र बच्चे।"
    ),

    steps=(

        [
            "Confirm enrollment in an eligible school.",
            "Contact school administration regarding meal availability.",
            "Receive the benefit through the school programme."
        ],

        [
            "पात्र विद्यालय में नामांकन की पुष्टि करें।",
            "भोजन सुविधा के लिए विद्यालय प्रशासन से संपर्क करें।",
            "विद्यालय कार्यक्रम के माध्यम से लाभ प्राप्त करें।"
        ]
    )
)


# ==========================================
# 68. NATIONAL CAREER SERVICE
# ==========================================

add(

    68,

    "national career",

    "https://ncs.gov.in/",

    benefits=(

        [
            "Free job search and employment-related services.",
            "Job matching and career information.",
            "Career counselling and job fair information.",
            "No guarantee of employment."
        ],

        [
            "निःशुल्क नौकरी खोज और रोजगार संबंधी सेवाएं।",
            "उपयुक्त नौकरियों और करियर की जानकारी।",
            "करियर मार्गदर्शन और रोजगार मेले की जानकारी।",
            "नौकरी मिलने की गारंटी नहीं।"
        ]
    ),

    eligibility=(

        "Job seekers and citizens seeking career-related services, subject to the requirements of individual vacancies and services.",

        "नौकरी खोजने वाले और करियर संबंधी सेवाएं चाहने वाले नागरिक। प्रत्येक नौकरी और सेवा की अलग पात्रता लागू होती है।"
    ),

    steps=(

        [
            "Visit ncs.gov.in.",
            "Register as a job seeker.",
            "Complete your profile.",
            "Search for relevant vacancies and career services.",
            "Apply according to the employer requirements."
        ],

        [
            "ncs.gov.in खोलें।",
            "नौकरी चाहने वाले व्यक्ति के रूप में पंजीकरण करें।",
            "अपना प्रोफाइल पूरा करें।",
            "संबंधित नौकरी और करियर सेवाएं खोजें।",
            "नियोक्ता की आवश्यकताओं के अनुसार आवेदन करें।"
        ]
    ),

    helpline=(

        "1514",

        "1514"
    )
)


# ==========================================
# DATABASE VALIDATION
# ==========================================

def normalize(value):

    return " ".join(

        re.sub(
            r"[-_]",
            " ",
            str(value or "").casefold()
        ).split()
    )


def records_from(data):

    if isinstance(data, dict):

        return data.get("schemes")

    return data


def available(value):

    if isinstance(value, list):

        return any(
            available(item) for item in value
        )

    return bool(
        value is not None
        and str(value).strip()
    )


# ==========================================
# ALL 70 SCHEMES COMPLETENESS REPORT
# ==========================================

def build_report(schemes):

    required_fields = [

        "description",

        "benefits",

        "eligibility",

        "documents",

        "application_steps",

        "offline_application",

        "deadline",

        "helpline",

        "official_website"
    ]

    report = []

    for scheme in schemes:

        missing = [

            field for field in required_fields

            if not available(
                scheme.get(field)
            )
        ]

        hindi_missing = [

            field

            for field in (
                "benefits",
                "eligibility",
                "documents",
                "application_steps"
            )

            if not available(
                scheme.get(field + "_hindi")
                or scheme.get(field + "_hi")
            )
        ]

        report.append({

            "scheme_id": scheme.get("id"),

            "name": scheme.get("name"),

            "data_status": scheme.get(
                "data_status",
                "existing"
            ),

            "available_fields":
                len(required_fields) - len(missing),

            "total_fields":
                len(required_fields),

            "missing_fields": missing,

            "missing_hindi_fields":
                hindi_missing,

            "verification_required":
                scheme.get(
                    "verification_required",
                    True
                )
        })

    return report


# ==========================================
# SAFE KNOWLEDGE BASE UPDATE
# ==========================================

def main():

    print("=" * 55)

    print("UP JANSAHAYAK KNOWLEDGE BASE UPGRADE")

    print("=" * 55)

    if not DATA_PATH.is_file():

        raise SystemExit(
            "ERROR: data/schemes.json not found."
        )

    original = json.loads(

        DATA_PATH.read_text(
            encoding="utf-8-sig"
        )
    )

    schemes = records_from(original)

    if not isinstance(schemes, list):

        raise SystemExit(
            "ERROR: Invalid scheme database format."
        )

    if not all(
        isinstance(s, dict)
        for s in schemes
    ):

        raise SystemExit(
            "ERROR: Invalid scheme record."
        )

    ids_before = [

        str(s.get("id", ""))

        for s in schemes
    ]

    if (
        len(schemes) != 70
        or len(set(ids_before)) != 70
        or set(ids_before) != {
            str(i) for i in range(1, 71)
        }
    ):

        raise SystemExit(
            "ERROR: Expected 70 unique scheme IDs from 1 to 70. No files changed."
        )

    by_id = {

        str(s["id"]): s

        for s in schemes
    }


    # ==========================================
    # PREVENT WRONG SCHEME UPDATES
    # ==========================================

    problems = []

    for scheme_id, update in UPDATES.items():

        scheme = by_id[scheme_id]

        name = normalize(
            scheme.get("name")
        )

        expected = normalize(
            update["expected_name"]
        )

        if expected not in name:

            problems.append({

                "id": scheme_id,

                "expected": expected,

                "actual": name
            })

    if problems:

        print("SCHEME NAME MISMATCH:")

        print(json.dumps(
            problems,
            ensure_ascii=False,
            indent=2
        ))

        raise SystemExit(
            "Update stopped. No files changed."
        )


    # ==========================================
    # BACKUP EXISTING DATABASE
    # ==========================================

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_folder = ROOT / "backups"

    backup_folder.mkdir(
        exist_ok=True
    )

    backup = backup_folder / (

        "schemes_before_complete_upgrade_"

        + timestamp

        + ".json"
    )

    shutil.copy2(
        DATA_PATH,
        backup
    )


    # ==========================================
    # MERGE VERIFIED AVAILABLE INFORMATION
    # ==========================================

    updated_count = 0

    for scheme_id, update in UPDATES.items():

        scheme = by_id[scheme_id]

        new_data = update["data"]

        scheme.update(new_data)

        scheme["source_url"] = update["source"]

        scheme["source_reviewed_on"] = REVIEW_DATE

        scheme["data_status"] = "partially_enriched"

        scheme["verification_required"] = True

        scheme["eligibility_verified"] = False

        if "documents" in new_data:

            scheme["documents_verified"] = False

        existing_sources = scheme.get(
            "field_sources", {}
        )

        if not isinstance(
            existing_sources, dict
        ):

            existing_sources = {}

        for field in new_data:

            existing_sources[field] = {

                "url": update["source"],

                "review_date": REVIEW_DATE
            }

        scheme["field_sources"] = existing_sources

        scheme["verification_note"] = (

            "Selected information has been expanded "
            "using published references. Application "
            "availability, complete document lists, "
            "current rules and individual eligibility "
            "require official confirmation."
        )

        updated_count += 1

        print(

            "UPDATED:",

            scheme_id,

            scheme.get("name")
        )


    # ==========================================
    # PRESERVE ALL 70 RECORDS AND IDs
    # ==========================================

    ids_after = [

        str(s["id"])

        for s in schemes
    ]

    if ids_before != ids_after:

        raise SystemExit(
            "ERROR: Database IDs changed unexpectedly."
        )


    # ==========================================
    # WRITE UPDATED DATABASE SAFELY
    # ==========================================

    temp = DATA_PATH.with_suffix(
        ".json.tmp"
    )

    temp.write_text(

        json.dumps(

            original,

            ensure_ascii=False,

            indent=4
        ),

        encoding="utf-8"
    )

    checked = records_from(

        json.loads(

            temp.read_text(
                encoding="utf-8"
            )
        )
    )

    if (

        len(checked) != 70

        or [

            str(s["id"])

            for s in checked

        ] != ids_before
    ):

        temp.unlink(
            missing_ok=True
        )

        raise SystemExit(
            "ERROR: Final database validation failed."
        )

    temp.replace(DATA_PATH)


    # ==========================================
    # GENERATE COMPLETENESS REPORT
    # ==========================================

    report = build_report(
        schemes
    )

    report_path = ROOT / (

        "knowledge_base_report.json"
    )

    enriched_count = sum(

        1 for scheme in schemes

        if scheme.get("data_status")
        == "partially_enriched"
    )

    report_data = {

        "total_schemes": len(schemes),

        "updated_in_this_run": updated_count,

        "partially_enriched_records":
            enriched_count,

        "other_records":
            len(schemes) - enriched_count,

        "fully_verified": False,

        "schemes": report
    }

    report_path.write_text(

        json.dumps(

            report_data,

            ensure_ascii=False,

            indent=4
        ),

        encoding="utf-8"
    )


    # ==========================================
    # FINAL OUTPUT
    # ==========================================

    print("\n" + "=" * 55)

    print("TOTAL SCHEME RECORDS:", len(schemes))

    print("RECORDS UPDATED:", updated_count)

    print("PARTIALLY ENRICHED:", enriched_count)

    print(

        "OTHER RECORDS:",

        len(schemes) - enriched_count
    )

    print("BACKUP:", backup)

    print("REPORT:", report_path)

    print("ALL ORIGINAL IDs PRESERVED")

    print("HINDI AND ENGLISH DATA UPDATED")

    print("VERIFICATION WARNINGS PRESERVED")

    print("EXTERNAL API CALLS: 0")

    print("KNOWLEDGE BASE UPGRADE COMPLETE")

    print("=" * 55)


if __name__ == "__main__":

    main()