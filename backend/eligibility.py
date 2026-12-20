import json
import re
import math

from flask import Blueprint, request, jsonify

from database import (
    get_family,
    get_citizen,
    get_all_schemes
)


# ============== API BLUEPRINT ==============

eligibility_api = Blueprint(
    "eligibility_api",
    __name__
)


# ============== UTILITIES ==============

def normalize(value):

    return " ".join(
        re.sub(
            r"[-_]",
            " ",
            str(value or "").casefold()
        ).split()
    )


def tr(language, en, hi):

    return hi if language == "hi" else en


def number(value):

    if value is None or isinstance(value, bool):
        return None

    try:

        result = float(value)

        if not math.isfinite(result) or result < 0:
            return None

        return result

    except (ValueError, TypeError):

        return None


def flag(value):

    value = str(value).strip().casefold()

    if value in ("1", "yes", "true"):
        return True

    if value in ("0", "no", "false"):
        return False

    return None


def localized(scheme, field, language):

    if language == "hi":

        return (
            scheme.get(field + "_hindi")
            or scheme.get(field + "_hi")
            or scheme.get(field, "")
        )

    return scheme.get(field, "")


# ============== ELIGIBILITY ENGINE ==============

def evaluate_scheme(
    citizen,
    scheme,
    language="en",
    family_income=None
):

    scheme_id = str(
        scheme.get("id", "")
    )

    name = normalize(
        scheme.get("name")
    )

    occupation = normalize(
        citizen.get("occupation")
    )

    gender = normalize(
        citizen.get("gender")
    )

    state = normalize(
        citizen.get("state")
    )

    age = number(
        citizen.get("age")
    )

    # Family income is different from individual income.

    income = number(

        family_income

        if family_income is not None

        else citizen.get("family_annual_income")
    )

    land_owner = flag(
        citizen.get("land_owner")
    )

    disability = flag(
        citizen.get("disability")
    )

    disability_percent = number(
        citizen.get("disability_percent")
    )

    lpg_connection = flag(
        citizen.get("has_lpg_connection")
    )

    tax_payer = flag(
        citizen.get("income_tax_payer")
    )

    status = "needs_verification"

    reasons = []

    verification = []

    checks = []

    rules_configured = True


    # ============== HELPER FUNCTIONS ==============

    def reason(en, hi):

        reasons.append(
            tr(language, en, hi)
        )


    def verify(en, hi):

        message = tr(language, en, hi)

        if message not in verification:

            verification.append(message)


    def check(condition, en, hi):

        checks.append(condition)

        if condition is None:

            verify(en, hi)

        elif condition:

            reason(
                "Matched: " + en,
                "मेल खाता है: " + hi
            )

        else:

            reason(
                "Not matched: " + en,
                "मेल नहीं खाता: " + hi
            )


    def check_up():

        valid_states = (
            "uttar pradesh",
            "up",
            "u.p.",
            "उत्तर प्रदेश"
        )

        check(

            state in valid_states

            if state not in ("", "unknown")
            else None,

            "Uttar Pradesh residence",

            "उत्तर प्रदेश का निवास"
        )


    def check_age(minimum, maximum=None):

        if age is None:

            condition = None

        elif maximum is None:

            condition = age >= minimum

        else:

            condition = minimum <= age <= maximum

        if maximum is None:

            check(
                condition,
                f"Minimum age {minimum} years",
                f"न्यूनतम आयु {minimum} वर्ष"
            )

        else:

            check(
                condition,
                f"Age between {minimum} and {maximum}",
                f"आयु {minimum} से {maximum} वर्ष"
            )


    def check_female():

        if gender in (
            "female", "woman", "महिला"
        ):

            condition = True

        elif gender in (
            "male", "man", "पुरुष"
        ):

            condition = False

        else:

            condition = None

        check(
            condition,
            "Female beneficiary profile",
            "महिला लाभार्थी प्रोफाइल"
        )


    # ============== PM KISAN ==============
    # ID 1

    if scheme_id == "1":

        check(

            True if land_owner is True else None,

            "Agricultural land ownership recorded",

            "कृषि भूमि स्वामित्व दर्ज है"
        )

        verify(

            "Verify cultivable family land records and official exclusion conditions.",

            "परिवार की कृषि भूमि और आधिकारिक अपवर्जन शर्तों की जांच करें।"
        )


    # ============== AYUSHMAN BHARAT ==============
    # ID 2

    elif scheme_id == "2":

        reason(

            "Healthcare assistance scheme.",

            "स्वास्थ्य सहायता योजना।"
        )

        verify(

            "Check official beneficiary records and applicable eligibility rules.",

            "आधिकारिक लाभार्थी सूची और पात्रता नियमों की जांच करें।"
        )


    # ============== UP SCHOLARSHIP ==============
    # ID 3

    elif scheme_id == "3":

        check_up()

        check(

            occupation == "student"

            if occupation not in ("", "unknown")
            else None,

            "Student profile recorded",

            "विद्यार्थी प्रोफाइल दर्ज है"
        )

        verify(

            "Verify course, institution, category and applicable income limits.",

            "पाठ्यक्रम, संस्थान, श्रेणी और लागू आय सीमा की जांच करें।"
        )


    # ============== PM AWAS YOJANA ==============
    # ID 4

    elif scheme_id == "4":

        reason(

            "Housing assistance may be relevant.",

            "आवास सहायता योजना प्रासंगिक हो सकती है।"
        )

        verify(

            "Verify house ownership, household income and rural or urban scheme conditions.",

            "मकान स्वामित्व, पारिवारिक आय और ग्रामीण या शहरी नियमों की जांच करें।"
        )


    # ============== KANYA SUMANGALA ==============
    # ID 5

    elif scheme_id == "5":

        check_up()

        check_female()

        check(

            income <= 300000

            if income is not None
            else None,

            "Annual family income up to Rs. 300000",

            "वार्षिक पारिवारिक आय 3 लाख रुपये तक"
        )

        verify(

            "Verify applicable benefit stage, age, educational enrollment, family size and exceptions.",

            "लाभ का चरण, आयु, शैक्षणिक प्रवेश, परिवार का आकार और अपवाद जांचें।"
        )


    # ============== PM UJJWALA ==============
    # ID 6

    elif scheme_id == "6":

        check_female()

        check_age(18)

        check(

            not lpg_connection

            if lpg_connection is not None
            else None,

            "No existing household LPG connection",

            "परिवार में पहले से एलपीजी कनेक्शन नहीं है"
        )

        verify(

            "Verify poor household status and required deprivation declaration.",

            "गरीब परिवार की स्थिति और आवश्यक वंचना घोषणा पत्र की जांच करें।"
        )


    # ============== PM FASAL BIMA ==============
    # ID 7

    elif scheme_id == "7":

        farmer = occupation in (

            "farmer",
            "agriculture",
            "tenant farmer",
            "sharecropper",
            "cultivator"
        )

        check(

            True if farmer else None,

            "Agricultural occupation recorded",

            "कृषि व्यवसाय दर्ज है"
        )

        verify(

            "Verify notified crop, area, cultivation proof and seasonal enrollment.",

            "अधिसूचित फसल, क्षेत्र, खेती के प्रमाण और मौसमी पंजीकरण की जांच करें।"
        )


    # ============== PM VISHWAKARMA ==============
    # ID 8

    elif scheme_id == "8":

        check_age(18)

        trades = {

            "carpenter",
            "boat maker",
            "armourer",
            "blacksmith",
            "tool maker",
            "locksmith",
            "goldsmith",
            "potter",
            "sculptor",
            "stone carver",
            "stone breaker",
            "cobbler",
            "shoemaker",
            "mason",
            "basket maker",
            "mat maker",
            "broom maker",
            "coir weaver",
            "toy maker",
            "doll maker",
            "barber",
            "garland maker",
            "washerman",
            "tailor",
            "fishing net maker"
        }

        check(

            True if occupation in trades else None,

            "Relevant traditional occupation recorded",

            "संबंधित पारंपरिक व्यवसाय दर्ज है"
        )

        verify(

            "Verify notified trade, self-employment, family restrictions and previous government loan conditions.",

            "निर्धारित व्यवसाय, स्वरोजगार, पारिवारिक प्रतिबंध और पूर्व सरकारी ऋण की शर्तें जांचें।"
        )


    # ============== ATAL PENSION ==============
    # ID 9

    elif scheme_id == "9":

        check_age(18, 40)

        if tax_payer is True:

            check(

                False,

                "Not an income-tax payer",

                "आयकरदाता नहीं है"
            )

        elif tax_payer is False:

            reason(

                "No current income-tax payer status recorded.",

                "वर्तमान आयकरदाता स्थिति दर्ज नहीं है।"
            )

        verify(

            "Verify current and previous income-tax payer status.",

            "वर्तमान और पूर्व आयकरदाता स्थिति की जांच करें।"
        )

        verify(

            "Verify Indian citizenship, savings account and enrollment requirements.",

            "भारतीय नागरिकता, बचत खाता और पंजीकरण नियमों की जांच करें।"
        )


    # ============== UP OLD AGE PENSION ==============
    # ID 10

    elif scheme_id == "10":

        check_up()

        check_age(60)

        verify(

            "Verify the current rural or urban income limit, poverty status and existing pension benefits.",

            "वर्तमान ग्रामीण या शहरी आय सीमा, गरीबी की स्थिति और मौजूदा पेंशन लाभ की जांच करें।"
        )


    # ============== UP DIVYANG PENSION ==============
    # ID 11

    elif scheme_id == "11":

        check_up()

        check_age(18)

        if disability_percent is not None:

            check(

                disability_percent >= 40,

                "Disability percentage of at least 40",

                "दिव्यांगता कम से कम 40 प्रतिशत"
            )

        elif disability is True:

            reason(

                "Disability recorded in the profile.",

                "प्रोफाइल में दिव्यांगता दर्ज है।"
            )

            verify(

                "Verify disability percentage and certificate.",

                "दिव्यांगता प्रतिशत और प्रमाण पत्र की जांच करें।"
            )

            checks.append(None)

        else:

            verify(

                "Disability certification is not available in the profile.",

                "प्रोफाइल में दिव्यांगता प्रमाण पत्र उपलब्ध नहीं है।"
            )

            checks.append(None)

        verify(

            "Verify income conditions and existing pension or assistance benefits.",

            "आय संबंधी शर्तों और मौजूदा पेंशन या सहायता लाभ की जांच करें।"
        )


    # ============== DIGISHAKTI TABLET YOJANA ==============

    elif name == normalize(
        "Swami Vivekananda Yuva Sashaktikaran Yojana (DigiShakti)"
    ):

        check(

            True

            if occupation in (
                "student",
                "college student",
                "trainee"
            )

            else None,

            "Student or trainee profile recorded",

            "विद्यार्थी या प्रशिक्षु प्रोफाइल दर्ज है"
        )

        verify(

            "Verify eligible course, institution, student data upload, institutional verification and device allocation.",

            "पात्र पाठ्यक्रम, संस्थान, विद्यार्थी विवरण, संस्थान सत्यापन और उपकरण आवंटन की जांच करें।"
        )

        reason(

            "Contact the institution's DigiShakti coordinator for distribution guidance.",

            "टैबलेट वितरण की जानकारी के लिए संस्थान के डिजिशक्ति समन्वयक से संपर्क करें।"
        )


    # ============== CM KAMAL YOJANA ==============

    elif name == normalize(
        "CM KAMAL Yojana (Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana)"
    ):

        check_up()

        check_female()

        verify(

            "Verify official age cut-off, voter registration, family restrictions, exclusions and current application requirements.",

            "आधिकारिक आयु सीमा, मतदाता पंजीकरण, परिवार संबंधी प्रतिबंध, अपात्रता और वर्तमान आवेदन नियमों की जांच करें।"
        )

        reason(

            "Preliminary screening only. Financial assistance is subject to official approval.",

            "यह प्रारंभिक पात्रता जांच है। आर्थिक सहायता आधिकारिक स्वीकृति पर निर्भर है।"
        )


    # ADVANCED ELIGIBILITY RULES V2


    # ==========================================
    # 14. PM EMPLOYMENT GENERATION PROGRAMME
    # ==========================================

    elif scheme_id == "14":

        check(

            None if age is None or age == 18
            else age > 18,

            "Applicant above 18 years of age",

            "आवेदक की आयु 18 वर्ष से अधिक"
        )

        check(

            flag(citizen.get("planning_new_enterprise")),

            "Planning an eligible new enterprise",

            "पात्र नया उद्यम स्थापित करने की योजना"
        )

        verify(

            "Verify project cost, educational qualification, previous subsidy, business activity and bank approval.",

            "परियोजना लागत, शैक्षणिक योग्यता, पूर्व सब्सिडी, व्यवसाय और बैंक स्वीकृति की जांच करें।"
        )


    # ==========================================
    # 15. PM SHRAM YOGI MAANDHAN
    # ==========================================

    elif scheme_id == "15":

        check_age(18, 40)

        monthly_income = number(
            citizen.get("monthly_income")
        )

        check(

            monthly_income <= 15000
            if monthly_income is not None
            else None,

            "Individual monthly income up to Rs. 15000",

            "व्यक्तिगत मासिक आय 15000 रुपये तक"
        )

        check(

            flag(citizen.get("unorganised_worker")),

            "Unorganised sector worker",

            "असंगठित क्षेत्र का श्रमिक"
        )

        check(

            not tax_payer
            if tax_payer is not None
            else None,

            "Not an income-tax payer",

            "आयकरदाता नहीं है"
        )

        verify(

            "Verify EPFO, ESIC, NPS coverage, actual monthly income and pension contribution requirements.",

            "ईपीएफओ, ईएसआईसी, एनपीएस, वास्तविक मासिक आय और पेंशन अंशदान की शर्तें जांचें।"
        )


    # ==========================================
    # 16. E-SHRAM REGISTRATION
    # ==========================================

    elif scheme_id == "16":

        check_age(16, 59)

        check(

            flag(citizen.get("unorganised_worker")),

            "Unorganised worker status",

            "असंगठित श्रमिक की स्थिति"
        )

        check(

            not tax_payer
            if tax_payer is not None
            else None,

            "Not an income-tax payer",

            "आयकरदाता नहीं है"
        )

        verify(

            "Verify employment type, social security coverage and current registration requirements.",

            "रोजगार का प्रकार, सामाजिक सुरक्षा और वर्तमान पंजीकरण शर्तें जांचें।"
        )

        reason(

            "Registration does not guarantee a cash benefit.",

            "पंजीकरण से नकद सहायता की गारंटी नहीं मिलती।"
        )


    # ==========================================
    # 17. PM JEEVAN JYOTI BIMA YOJANA
    # ==========================================

    elif scheme_id == "17":

        check_age(18, 50)

        check(

            flag(citizen.get("has_bank_account")),

            "Bank or eligible post office account available",

            "बैंक या पात्र डाकघर खाता उपलब्ध है"
        )

        verify(

            "These are new enrollment age conditions. Verify existing policy renewal, premium, auto-debit consent and participating institution.",

            "ये नए पंजीकरण की आयु संबंधी शर्तें हैं। मौजूदा बीमा नवीनीकरण, प्रीमियम, ऑटो डेबिट सहमति और संबंधित संस्था की जांच करें।"
        )


    # ==========================================
    # 18. PM SURAKSHA BIMA YOJANA
    # ==========================================

    elif scheme_id == "18":

        check_age(18, 70)

        check(

            flag(citizen.get("has_bank_account")),

            "Bank or eligible post office account available",

            "बैंक या पात्र डाकघर खाता उपलब्ध है"
        )

        verify(

            "Verify enrollment, applicable coverage age, annual premium and auto-debit consent.",

            "पंजीकरण, लागू बीमा आयु, वार्षिक प्रीमियम और ऑटो डेबिट सहमति की जांच करें।"
        )


    # ==========================================
    # 19. PM JAN DHAN YOJANA
    # ==========================================

    elif scheme_id == "19":

        bank_account = flag(
            citizen.get("has_bank_account")
        )

        check(

            not bank_account
            if bank_account is not None
            else None,

            "Citizen is currently unbanked",

            "नागरिक के पास वर्तमान में बैंक खाता नहीं है"
        )

        verify(

            "Verify age-specific account opening requirements, bank KYC and existing account status. Overdraft eligibility is separate.",

            "आयु के अनुसार खाता खोलने के नियम, बैंक केवाईसी और मौजूदा खाते की स्थिति जांचें। ओवरड्राफ्ट की पात्रता अलग है।"
        )


    # ==========================================
    # 20. SUKANYA SAMRIDDHI YOJANA
    # ==========================================

    elif scheme_id == "20":

        check_female()

        check(

            age < 10
            if age is not None
            else None,

            "Girl child below 10 years for new account",

            "नया खाता खोलने के लिए बालिका की आयु 10 वर्ष से कम"
        )

        verify(

            "Verify guardian details, citizenship, existing Sukanya accounts and family limits.",

            "अभिभावक का विवरण, नागरिकता, मौजूदा सुकन्या खाते और पारिवारिक सीमा जांचें।"
        )

        reason(

            "This is a savings scheme requiring deposits, not a free cash grant.",

            "यह जमा राशि वाली बचत योजना है, मुफ्त नकद अनुदान नहीं।"
        )


    # ==========================================
    # 24. ONE NATION ONE RATION CARD
    # ==========================================

    elif scheme_id == "24":

        check(

            flag(citizen.get("nfsa_beneficiary")),

            "Existing NFSA ration beneficiary",

            "मौजूदा राष्ट्रीय खाद्य सुरक्षा राशन लाभार्थी"
        )

        verify(

            "Verify active NFSA beneficiary status, ration entitlement and portability authentication.",

            "सक्रिय एनएफएसए लाभार्थी स्थिति, राशन पात्रता और पोर्टेबिलिटी सत्यापन जांचें।"
        )

        reason(

            "This service provides ration portability, not a separate cash benefit.",

            "यह राशन पोर्टेबिलिटी सेवा है, अलग नकद सहायता नहीं।"
        )


    # ==========================================
    # 27. PM VIDYALAXMI
    # ==========================================

    elif scheme_id == "27":

        check(

            flag(
                citizen.get(
                    "eligible_higher_education_institution"
                )
            ),

            "Admission in an eligible higher education institution",

            "पात्र उच्च शिक्षण संस्थान में प्रवेश"
        )

        check(

            flag(citizen.get("merit_based_admission")),

            "Merit-based admission recorded",

            "योग्यता आधारित प्रवेश दर्ज है"
        )

        if occupation in (

            "student",
            "college student",
            "university student",
            "विद्यार्थी"

        ):

            reason(

                "Student profile recorded.",

                "विद्यार्थी प्रोफाइल दर्ज है।"
            )

        if income is not None:

            if income <= 800000:

                reason(

                    "Family income is within the published Rs. 8 lakh limit for the applicable interest subvention.",

                    "पारिवारिक आय लागू ब्याज सहायता की प्रकाशित 8 लाख रुपये की सीमा के भीतर है।"
                )

            else:

                reason(

                    "Family income exceeds the published interest subvention threshold. Education loan eligibility must be assessed separately.",

                    "पारिवारिक आय प्रकाशित ब्याज सहायता सीमा से अधिक है। शिक्षा ऋण की पात्रता अलग से जांचें।"
                )

        verify(

            "Verify current institution eligibility, admission, course, bank conditions and separate interest subsidy requirements.",

            "वर्तमान संस्थान पात्रता, प्रवेश, पाठ्यक्रम, बैंक की शर्तें और अलग ब्याज सब्सिडी नियम जांचें।"
        )


    # ==========================================
    # 32. CM YUVA UDYAMI VIKAS ABHIYAN
    # ==========================================

    elif scheme_id == "32":

        check_up()

        check_age(21, 40)

        education_class = number(
            citizen.get("education_class")
        )

        if education_class is not None and education_class >= 8:

            reason(

                "Class 8 or higher educational level recorded.",

                "कक्षा 8 या उससे अधिक की शिक्षा दर्ज है।"
            )

        check(

            flag(
                citizen.get(
                    "eligible_skill_training"
                )
            ),

            "Eligible skill or vocational qualification recorded",

            "पात्र कौशल या व्यावसायिक प्रशिक्षण योग्यता दर्ज है"
        )

        verify(

            "Verify permanent UP residence, minimum education, recognised skill training, previous subsidy restrictions and project report.",

            "उत्तर प्रदेश का स्थायी निवास, न्यूनतम शिक्षा, मान्यता प्राप्त कौशल प्रशिक्षण, पूर्व सब्सिडी प्रतिबंध और परियोजना रिपोर्ट जांचें।"
        )

        reason(

            "Financial support is subject to loan approval and repayment conditions.",

            "आर्थिक सहायता ऋण स्वीकृति और पुनर्भुगतान शर्तों पर निर्भर है।"
        )


    # ==========================================
    # 63. PM KISAN MAANDHAN YOJANA
    # ==========================================

    elif scheme_id == "63":

        check_age(18, 40)

        check(

            True if land_owner is True else None,

            "Agricultural land ownership recorded",

            "कृषि भूमि स्वामित्व दर्ज है"
        )

        land_area = number(

            citizen.get("cultivable_land_hectares")
        )

        check(

            0 < land_area <= 2
            if land_area is not None
            else None,

            "Cultivable landholding up to 2 hectares",

            "खेती योग्य भूमि 2 हेक्टेयर तक"
        )

        verify(

            "Verify official land records, applicable land-record cut-off date, small or marginal farmer status and pension exclusion rules.",

            "आधिकारिक भूमि रिकॉर्ड, लागू भूमि रिकॉर्ड की कटऑफ तारीख, लघु या सीमांत किसान स्थिति और पेंशन अपात्रता नियम जांचें।"
        )

        reason(

            "This is a contributory pension scheme.",

            "यह अंशदान आधारित पेंशन योजना है।"
        )

    # CATALOGUE SCREENING V3
    elif scheme_id in ('12', '13', '21', '22', '23', '25', '26', '28', '29', '30', '31', '33', '34', '35', '36', '38', '39', '40', '41', '42', '43', '44', '45', '46', '47', '48', '49', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '64', '65', '66', '67', '68', '69'):
        rules = {'12': ('street_vendor', 'Street vending activity', 'रेहड़ी पटरी का कार्य', 'vendor', False), '13': ('business_finance_needed', 'Micro enterprise financing need', 'सूक्ष्म व्यवसाय ऋण की आवश्यकता', '', False), '21': ('maternity_beneficiary', 'Potential maternity beneficiary', 'संभावित मातृत्व लाभार्थी', '', False), '22': ('maternity_beneficiary', 'Potential maternity beneficiary', 'संभावित मातृत्व लाभार्थी', '', False), '23': ('primary_earner_deceased', 'Death of primary family earner', 'परिवार के मुख्य कमाने वाले की मृत्यु', '', True), '25': ('odop_artisan', 'District ODOP product activity', 'जिले के ओडीओपी उत्पाद का कार्य', '', True), '26': ('seeking_apprenticeship', 'Seeking apprenticeship training', 'अप्रेंटिसशिप प्रशिक्षण की आवश्यकता', '', False), '28': ('cultivates_land', 'Cultivating agricultural land', 'कृषि भूमि पर खेती', 'farmer', False), '29': ('agricultural_produce_seller', 'Agricultural produce selling activity', 'कृषि उपज बेचने का कार्य', '', False), '30': ('residential_rooftop_solar_interest', 'Residential rooftop solar requirement', 'घरेलू छत पर सौर ऊर्जा की आवश्यकता', '', False), '31': ('widow_status', 'Widow status recorded', 'विधवा स्थिति दर्ज है', 'widow', True), '33': ('planning_new_enterprise', 'Planning a new enterprise', 'नया उद्यम स्थापित करने की योजना', '', True), '34': ('traditional_artisan', 'Artisan or covered trade activity', 'कारीगर या संबंधित व्यवसाय', 'artisan', True), '35': ('odop_enterprise', 'District ODOP enterprise', 'जिले का ओडीओपी उद्यम', '', True), '36': ('odop_enterprise', 'District ODOP enterprise', 'जिले का ओडीओपी उद्यम', '', True), '38': ('seeking_skill_training', 'Skill training requirement for SC/ST applicant', 'अनुसूचित जाति या जनजाति आवेदक का प्रशिक्षण', 'scst', True), '39': ('seeking_skill_training', 'Skill training requirement for OBC applicant', 'अन्य पिछड़ा वर्ग आवेदक का प्रशिक्षण', 'obc', True), '40': ('handicraft_artisan', 'Handicraft artisan activity', 'हस्तशिल्प कारीगरी का कार्य', '', True), '41': ('micro_small_enterprise', 'Micro or small enterprise', 'सूक्ष्म या लघु उद्यम', '', True), '42': ('micro_entrepreneur', 'Micro entrepreneur profile', 'सूक्ष्म उद्यमी प्रोफाइल', '', True), '43': ('handicraft_artisan', 'Handicraft artisan profile', 'हस्तशिल्प कारीगर प्रोफाइल', '', True), '44': ('dairy_project_planned', 'Dairy project planned', 'डेयरी परियोजना की योजना', 'dairy', True), '45': ('dairy_project_planned', 'Dairy project planned', 'डेयरी परियोजना की योजना', 'dairy', True), '46': ('indigenous_cattle_purchase_planned', 'Indigenous cattle purchase planned', 'देशी गाय खरीदने की योजना', '', True), '47': ('indigenous_dairy_cattle_owner', 'Indigenous dairy cattle ownership', 'देशी दुधारू गाय का स्वामित्व', '', True), '48': ('farm_household_accident_claim', 'Agricultural household accident claim', 'कृषक परिवार का दुर्घटना दावा', '', True), '49': ('bocw_maternity_household', 'Construction worker household maternity or child benefit', 'निर्माण श्रमिक परिवार में मातृत्व या शिशु लाभ', '', True), '50': ('bocw_student_dependent', 'Student dependent of construction worker', 'निर्माण श्रमिक का विद्यार्थी आश्रित', '', True), '51': ('residential_school_applicant', 'Residential school applicant profile', 'आवासीय विद्यालय आवेदक प्रोफाइल', '', True), '52': ('bocw_marriage_assistance_needed', 'Construction worker family marriage assistance request', 'निर्माण श्रमिक परिवार की विवाह सहायता का अनुरोध', '', True), '53': ('bocw_serious_illness_claim', 'Construction worker household medical claim', 'निर्माण श्रमिक परिवार का चिकित्सा सहायता दावा', '', True), '54': ('registered_bocw_worker', 'Registered construction worker profile', 'पंजीकृत निर्माण श्रमिक प्रोफाइल', '', True), '55': ('bocw_death_disability_claim', 'Construction worker death or disability claim', 'निर्माण श्रमिक मृत्यु या दिव्यांगता दावा', '', True), '56': ('bocw_training_applicant', 'Construction worker training applicant', 'निर्माण श्रमिक प्रशिक्षण आवेदक', '', True), '57': ('interfaith_marriage_award_requested', 'Marriage incentive assistance requested', 'विवाह प्रोत्साहन सहायता का अनुरोध', '', True), '58': ('assistive_device_needed', 'Assistive device need recorded', 'सहायक उपकरण की आवश्यकता दर्ज है', '', True), '59': ('assistive_device_needed', 'Assistive device need recorded', 'सहायक उपकरण की आवश्यकता दर्ज है', '', False), '60': ('marriage_assistance_needed', 'Marriage assistance request for OBC household', 'पिछड़ा वर्ग परिवार के लिए विवाह सहायता अनुरोध', 'obc', True), '61': ('solar_agriculture_project', 'Agricultural solar project requirement', 'कृषि सौर परियोजना की आवश्यकता', '', False), '62': ('agricultural_credit_needed', 'Agricultural or allied activity credit need', 'कृषि या संबद्ध कार्य के लिए ऋण आवश्यकता', 'farmer', False), '64': ('fisheries_activity', 'Fisheries or aquaculture activity', 'मत्स्य पालन या जलीय कृषि कार्य', 'fish', False), '65': ('fisheries_activity', 'Fisheries sector activity', 'मत्स्य क्षेत्र का कार्य', 'fish', False), '66': ('school_scholarship_applicant', 'School scholarship applicant profile', 'विद्यालय छात्रवृत्ति आवेदक प्रोफाइल', '', False), '67': ('school_meal_beneficiary', 'School meal beneficiary profile', 'विद्यालय भोजन लाभार्थी प्रोफाइल', '', False), '68': ('seeking_employment', 'Employment assistance requirement', 'रोजगार सहायता की आवश्यकता', 'job', False), '69': ('rural_livelihood_support_needed', 'Rural livelihood assistance requirement', 'ग्रामीण आजीविका सहायता की आवश्यकता', '', False)}
        groups = {'vendor': ('street vendor', 'street hawker', 'hawker', 'रेहड़ी वाला', 'फेरीवाला'), 'farmer': ('farmer', 'cultivator', 'tenant farmer', 'sharecropper', 'agriculture', 'किसान', 'कृषक'), 'artisan': ('artisan', 'carpenter', 'blacksmith', 'potter', 'tailor', 'barber', 'mason', 'कारीगर', 'दर्जी', 'बढ़ई'), 'dairy': ('dairy farmer', 'livestock farmer', 'dairy worker', 'पशुपालक', 'डेयरी किसान'), 'fish': ('fisher', 'fisherman', 'fish farmer', 'fishery worker', 'मछुआरा', 'मत्स्य पालक'), 'job': ('unemployed', 'job seeker', 'बेरोजगार')}

        field, en, hi, group, up = rules[scheme_id]

        explicit = flag(citizen.get(field))

        profile_match = occupation in groups.get(group, ())

        category = normalize(citizen.get("category"))

        if group == "widow":

            profile_match = normalize(
                citizen.get("marital_status")
            ) in (
                "widow",
                "widowed",
                "विधवा"
            )

        if group in ("scst", "obc"):

            allowed = (

                (
                    "sc",
                    "st",
                    "scheduled caste",
                    "scheduled tribe",
                    "अनुसूचित जाति",
                    "अनुसूचित जनजाति"
                )

                if group == "scst"

                else (
                    "obc",
                    "other backward class",
                    "other backward classes",
                    "अन्य पिछड़ा वर्ग"
                )
            )

            check(

                True if category in allowed else None,

                "Relevant category recorded; certificate required",

                "संबंधित श्रेणी दर्ज है; प्रमाण पत्र आवश्यक है"
            )

            profile_match = False

        if up:

            check(

                True if state in (
                    "up",
                    "u.p.",
                    "uttar pradesh",
                    "उत्तर प्रदेश"
                ) else None,

                "UP residence indicated; verify official domicile condition",

                "उत्तर प्रदेश निवास का संकेत; आधिकारिक निवास शर्त जांचें"
            )

        positive = (

            explicit is True

            or (
                explicit is None
                and profile_match
            )
        )

        check(
            True if positive else None,
            en,
            hi
        )

        if scheme_id in ("58", "59"):

            check(

                True if disability is True or (
                    disability_percent is not None
                    and disability_percent > 0
                ) else None,

                "Disability indicated; verify applicable certificate",

                "दिव्यांगता का संकेत; लागू प्रमाण पत्र जांचें"
            )

        if scheme_id in (
            "49", "50", "52", "53",
            "54", "55", "56"
        ):

            registered = flag(
                citizen.get("registered_bocw_worker")
            )

            household = flag(
                citizen.get("bocw_registered_household")
            )

            check(

                True if registered is True or household is True
                else None,

                "Worker or household registration indicated; verify applicable board record",

                "श्रमिक या परिवार पंजीकरण का संकेत; लागू बोर्ड रिकॉर्ड जांचें"
            )

        verify(

            "Confirm the current scheme notification, all applicable eligibility criteria, documents and application availability.",

            "वर्तमान योजना अधिसूचना, सभी लागू पात्रता शर्तें, दस्तावेज और आवेदन उपलब्धता की पुष्टि करें।"
        )

        reason(

            "Catalogue-based preliminary relevance screening; not a verified government eligibility decision.",

            "योजना सूची पर आधारित प्रारंभिक प्रासंगिकता जांच; यह सरकारी पात्रता निर्णय नहीं है।"
        )

    # ============== OTHER GOVERNMENT SCHEMES ==============

    else:

        rules_configured = False

        verify(

            "Automated screening rules are not yet configured for this scheme.",

            "इस योजना के स्वचालित पात्रता नियम अभी उपलब्ध नहीं हैं।"
        )


    # ============== DATABASE VERIFICATION ==============

    if flag(
        scheme.get("verification_required")
    ) is True:

        verify(

            "Some scheme details require further verification from official sources.",

            "योजना की कुछ जानकारियों का आधिकारिक स्रोत से सत्यापन आवश्यक है।"
        )


    # ============== FINAL SCREENING STATUS ==============

    if any(item is False for item in checks):

        status = "not_matched"

    elif checks and all(
        item is True for item in checks
    ):

        status = "potential_match"

    else:

        status = "needs_verification"


    # ============== RESULT ==============

    return {

        "scheme_id": scheme.get("id"),

        "scheme_name": localized(
            scheme, "name", language
        ),

        "category": scheme.get(
            "category", ""
        ),

        "status": status,

        "rules_configured": rules_configured,

        "reasons": reasons,

        "verification_required": verification,

        "benefits": localized(
            scheme, "benefits", language
        ),

        "eligibility": localized(
            scheme, "eligibility", language
        ),

        # Preserve compatibility with applications.py.

        "documents": scheme.get(
            "documents", []
        ),

        "documents_display": localized(
            scheme, "documents", language
        ),

        "documents_available": bool(
            scheme.get("documents")
            or scheme.get("documents_hindi")
        ),

        "application_steps": localized(
            scheme,
            "application_steps",
            language
        ),

        "offline_application": localized(
            scheme,
            "offline_application",
            language
        ),

        "helpline": localized(
            scheme,
            "helpline",
            language
        ),

        "official_website": scheme.get(
            "official_website", ""
        ),

        "source_url": scheme.get(
            "source_url",
            scheme.get("official_website", "")
        ),

        "profile_details": {

            "age": citizen.get("age"),

            "annual_income": citizen.get(
                "annual_income"
            ),

            "occupation": citizen.get(
                "occupation"
            ),

            "category": citizen.get(
                "category"
            ),

            "gender": citizen.get(
                "gender"
            ),

            "state": citizen.get(
                "state"
            )
        },

        "final_eligibility_confirmed": False
    }


# ============== CITIZEN RECOMMENDATIONS ==============

def recommend_schemes(
    citizen_id,
    language="en",
    family_income=None
):

    citizen = get_citizen(citizen_id)

    if citizen is None:
        return None

    schemes = get_all_schemes()

    results = [

        evaluate_scheme(

            citizen,

            scheme,

            language,

            family_income=family_income
        )

        for scheme in schemes
    ]

    potential = [

        item for item in results

        if item["status"] == "potential_match"
    ]

    verification = [

        item for item in results

        if item["status"] == "needs_verification"
    ]

    not_matched = [

        item for item in results

        if item["status"] == "not_matched"
    ]

    configured_count = sum(

        1 for item in results

        if item["rules_configured"]
    )

    return {

        "citizen_id": citizen_id,

        "citizen_name": citizen.get("name"),

        "total_schemes_checked": len(results),

        "rules_configured_count": configured_count,

        "potential_matches": potential,

        "needs_verification": verification,

        "not_matched": not_matched,

        "summary": {

            "potential_matches": len(potential),

            "needs_verification": len(verification),

            "not_matched": len(not_matched),

            "rules_configured": configured_count
        },

        "disclaimer": tr(

            language,

            "These are preliminary scheme recommendations. A potential match does not confirm official eligibility.",

            "ये प्रारंभिक योजना सुझाव हैं। संभावित योजना का अर्थ आधिकारिक पात्रता की पुष्टि नहीं है।"
        )
    }


# ============== FAMILY RECOMMENDATIONS ==============

def recommend_family(
    family_id,
    language="en"
):

    family_id = str(
        family_id or ""
    ).strip().upper()

    if not re.fullmatch(
        r"DEMO-FAM-[0-9]{3}",
        family_id
    ):

        return None

    family = get_family(family_id)

    if family is None:

        return None

    family_profile = family.get(
        "family", {}
    )

    # Only demonstration families are permitted.

    if flag(
        family_profile.get("is_demo")
    ) is not True:

        return None

    family_income = number(
        family_profile.get("annual_income")
    )

    recommendations = []

    members = family.get(
        "members", []
    )

    for member in members:

        citizen_id = member.get(
            "citizen_id"
        )

        if citizen_id is None:
            continue

        result = recommend_schemes(

            citizen_id,

            language,

            family_income=family_income
        )

        if result:

            recommendations.append(result)

    return {

        "family_id": family_id,

        "demo_mode": True,

        "district": family_profile.get(
            "district"
        ),

        "annual_income": family_profile.get(
            "annual_income"
        ),

        "total_members": len(members),

        "recommendations": recommendations
    }


# ============== FAMILY ID VOICE ENGINE ==============

def get_voice_family_recommendations(
    family_id,
    language="hi"
):

    family_id = str(
        family_id or ""
    ).strip().upper()

    language = "hi" if language == "hi" else "en"

    if not re.fullmatch(
        r"DEMO-FAM-[0-9]{3}",
        family_id
    ):

        return {

            "found": False,

            "message": tr(

                language,

                "Only demo Family IDs are supported.",

                "केवल डेमो फैमिली आईडी उपलब्ध हैं।"
            )
        }

    result = recommend_family(
        family_id,
        language
    )

    if not result:

        return {

            "found": False,

            "message": tr(

                language,

                "Demo family not found.",

                "डेमो परिवार नहीं मिला।"
            )
        }

    members = []

    for index, member in enumerate(

        result["recommendations"],

        start=1
    ):

        matches = []

        for scheme in member["potential_matches"]:

            matches.append({

                "scheme_id":
                    scheme["scheme_id"],

                "scheme_name":
                    scheme["scheme_name"],

                "benefits":
                    scheme["benefits"],

                "eligibility":
                    scheme["eligibility"],

                "reasons":
                    scheme["reasons"],

                "pending_checks":
                    scheme["verification_required"],

                "documents":
                    scheme["documents_display"],

                "documents_available":
                    scheme["documents_available"],

                "application_steps":
                    scheme["application_steps"],

                "offline_application":
                    scheme["offline_application"],

                "helpline":
                    scheme["helpline"],

                "official_website":
                    scheme["official_website"],

                "source_url":
                    scheme["source_url"],

                "final_eligibility_confirmed":
                    False
            })

        # Include schemes with configured rules
        # that need more information.

        pending_schemes = [

            {

                "scheme_id":
                    scheme["scheme_id"],

                "scheme_name":
                    scheme["scheme_name"],

                "pending_checks":
                    scheme["verification_required"]

            }

            for scheme in member["needs_verification"]

            if scheme["rules_configured"]
        ]

        members.append({

            # Do not return personal names or raw
            # profile information to Gemini.

            "member": tr(

                language,

                f"Demo Member {index}",

                f"डेमो सदस्य {index}"
            ),

            "total_schemes_checked":
                member["total_schemes_checked"],

            "rules_configured_count":
                member["rules_configured_count"],

            "potential_matches":
                matches,

            "pending_schemes":
                pending_schemes,

            "needs_verification_count":
                len(member["needs_verification"]),

            "not_matched_count":
                len(member["not_matched"])
        })

    return {

        "found": True,

        "demo_mode": True,

        "total_members":
            result["total_members"],

        "members": members,

        "final_eligibility_confirmed": False,

        "disclaimer": tr(

            language,

            "These are preliminary recommendations for a demonstration family. Official eligibility is not confirmed. Schemes without configured rules cannot be automatically assessed. Missing document information does not mean that documents are unnecessary.",

            "ये डेमो परिवार के लिए प्रारंभिक योजना सुझाव हैं। आधिकारिक पात्रता की पुष्टि नहीं हुई है। जिन योजनाओं के नियम उपलब्ध नहीं हैं उनकी स्वचालित पात्रता जांच संभव नहीं है। दस्तावेज की जानकारी उपलब्ध न होने का अर्थ यह नहीं है कि दस्तावेज आवश्यक नहीं हैं।"
        )
    }


# ============== RECOMMENDATION API ==============

@eligibility_api.route(
    "/api/recommendations",
    methods=["POST"]
)
def recommendations():

    data = request.get_json(
        silent=True
    )

    if not isinstance(data, dict):

        return jsonify({

            "status": "error",

            "error": "Invalid JSON request"

        }), 400

    family_id = data.get(
        "family_id", ""
    )

    if not isinstance(family_id, str):

        return jsonify({

            "status": "error",

            "error": "Invalid Family ID"

        }), 400

    family_id = family_id.strip().upper()

    language = (

        "hi"

        if data.get("language") == "hi"

        else "en"
    )

    if not re.fullmatch(
        r"DEMO-FAM-[0-9]{3}",
        family_id
    ):

        return jsonify({

            "status": "error",

            "error": "Only demo Family IDs are supported"

        }), 400

    result = recommend_family(

        family_id,

        language
    )

    if result is None:

        return jsonify({

            "status": "error",

            "error": "Demo family not found"

        }), 404

    return jsonify({

        "status": "success",

        "data": result
    })


# ============== LOCAL VOICE FAMILY TEST ==============

def test_voice_family():

    result = get_voice_family_recommendations(

        "DEMO-FAM-001",

        "en"
    )

    print("\nVOICE FAMILY TEST")

    print("=" * 50)

    print("FAMILY FOUND:", result["found"])

    if not result["found"]:

        print(result.get("message"))

        return False

    print("DEMO MODE:", result["demo_mode"])

    print("TOTAL MEMBERS:", result["total_members"])

    for member in result["members"]:

        print("\nMEMBER:", member["member"])

        print(

            "TOTAL SCHEMES CHECKED:",

            member["total_schemes_checked"]
        )

        print(

            "RULES CONFIGURED:",

            member["rules_configured_count"]
        )

        print(

            "POTENTIAL MATCHES:",

            len(member["potential_matches"])
        )

        for scheme in member["potential_matches"]:

            print("-", scheme["scheme_name"])

        print(

            "NEEDS VERIFICATION:",

            member["needs_verification_count"]
        )

        print(

            "NOT MATCHED:",

            member["not_matched_count"]
        )

    print("\nVOICE FAMILY ENGINE READY")

    print("FINAL ELIGIBILITY: NOT CONFIRMED")

    return True


# ============== START LOCAL TEST ==============

if __name__ == "__main__":

    print("=" * 50)

    print("UP JANSAHAYAK ELIGIBILITY ENGINE")

    print("FAMILY ID RECOMMENDATIONS")

    print("VOICE FAMILY INTEGRATION")

    print("=" * 50)

    print(

        "AVAILABLE SCHEME RECORDS:",

        len(get_all_schemes())
    )

    if not test_voice_family():

        raise SystemExit(
            "DEMO FAMILY TEST FAILED"
        )

    print("\nADVANCED ELIGIBILITY ENGINE READY")

    print("EXTERNAL API CALLS: 0")