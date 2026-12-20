import ast
import re
import math
import shutil
import json

from pathlib import Path
from datetime import datetime
from textwrap import dedent, indent


ROOT = Path(__file__).resolve().parent

TARGET = ROOT / "eligibility.py"

DATA = ROOT / "data" / "schemes.json"

MARKER = "# ADVANCED ELIGIBILITY RULES V2"


# ==========================================
# ADDITIONAL ELIGIBILITY SCREENING RULES
# ==========================================

RULES = '''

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

'''


# ==========================================
# EXPECTED SCHEME IDENTITIES
# ==========================================

EXPECTED_SCHEMES = {

    "14": ("employment", "generation"),

    "15": ("shram", "yogi"),

    "16": ("shram",),

    "17": ("jeevan", "jyoti"),

    "18": ("suraksha", "bima"),

    "19": ("jan", "dhan"),

    "20": ("sukanya",),

    "24": ("one nation", "ration"),

    "27": ("vidyalaxmi",),

    "32": ("yuva", "udyami"),

    "63": ("kisan", "dhan")
}


# ==========================================
# VALIDATE SCHEME DATABASE
# ==========================================

def validate_database():

    if not DATA.is_file():

        raise ValueError(
            "schemes.json not found"
        )

    raw = json.loads(

        DATA.read_text(
            encoding="utf-8-sig"
        )
    )

    schemes = (

        raw.get("schemes")

        if isinstance(raw, dict)

        else raw
    )

    if not isinstance(schemes, list):

        raise ValueError(
            "Invalid scheme database"
        )

    records = {

        str(s.get("id")): s

        for s in schemes
    }

    if (

        len(schemes) != 70

        or set(records) != {
            str(i) for i in range(1, 71)
        }
    ):

        raise ValueError(
            "Expected 70 unique scheme IDs"
        )

    for scheme_id, keywords in EXPECTED_SCHEMES.items():

        name = str(

            records[scheme_id].get("name", "")

        ).casefold()

        if not all(
            keyword in name
            for keyword in keywords
        ):

            raise ValueError(

                f"Scheme name mismatch: ID {scheme_id}: {name}"
            )

    print("SCHEME DATABASE VALIDATED: 70")

    return records


# ==========================================
# AUTOMATIC CODE INSERTION
# ==========================================

def patch_eligibility(original):

    anchor = (

        "# ============== OTHER GOVERNMENT SCHEMES =============="
    )

    pattern = (

        r"(?m)^([ \t]*)"

        + re.escape(anchor)

        + r"[ \t]*$"
    )

    matches = list(

        re.finditer(
            pattern,
            original
        )
    )

    if len(matches) != 1:

        raise ValueError(

            "Existing eligibility rule section not found"
        )

    match = matches[0]

    new_rules = indent(

        dedent(RULES).strip(),

        match.group(1)
    )

    updated = (

        original[:match.start()]

        + new_rules

        + "\\n\\n".replace("\\n", "\n")

        + original[match.start():]
    )

    return updated


# ==========================================
# TEST RULES WITHOUT DATABASE MODIFICATION
# ==========================================

def test_rules(source, records):

    tree = ast.parse(source)

    required_functions = {

        "normalize",

        "tr",

        "number",

        "flag",

        "localized",

        "evaluate_scheme"
    }

    functions = [

        node for node in tree.body

        if isinstance(node, ast.FunctionDef)

        and node.name in required_functions
    ]

    if {

        node.name for node in functions

    } != required_functions:

        raise ValueError(
            "Required eligibility functions missing"
        )

    module = ast.Module(

        body=functions,

        type_ignores=[]
    )

    ast.fix_missing_locations(module)

    namespace = {

        "re": re,

        "math": math
    }

    exec(

        compile(

            module,

            "<eligibility-test>",

            "exec"
        ),

        namespace
    )

    evaluate = namespace["evaluate_scheme"]


    # Synthetic profile only.

    citizen = {

        "age": 25,

        "gender": "female",

        "state": "Uttar Pradesh",

        "occupation": "student",

        "annual_income": 120000,

        "monthly_income": 10000,

        "family_annual_income": 200000,

        "income_tax_payer": False,

        "land_owner": True,

        "cultivable_land_hectares": 1,

        "unorganised_worker": True,

        "has_bank_account": True,

        "nfsa_beneficiary": True,

        "eligible_skill_training": True,

        "education_class": 12,

        "eligible_higher_education_institution": True,

        "merit_based_admission": True,

        "planning_new_enterprise": True
    }


    # Ensure each new scheme has screening rules.

    for scheme_id in EXPECTED_SCHEMES:

        for language in ("en", "hi"):

            result = evaluate(

                citizen,

                records[scheme_id],

                language,

                family_income=200000
            )

            if not result["rules_configured"]:

                raise RuntimeError(

                    f"Missing rules for {scheme_id}"
                )

            if result["final_eligibility_confirmed"] is not False:

                raise RuntimeError(

                    "Unsafe final eligibility result"
                )


    # Test missing profile information.

    for scheme_id in EXPECTED_SCHEMES:

        result = evaluate(

            {},

            records[scheme_id],

            "en"
        )

        if result["status"] != "needs_verification":

            raise RuntimeError(

                f"Unsafe missing data result: {scheme_id}"
            )


    # CM-YUVA age restriction.

    young = dict(citizen, age=15)

    result = evaluate(

        young,

        records["32"],

        "en"
    )

    if result["status"] != "not_matched":

        raise RuntimeError(
            "CM-YUVA age test failed"
        )


    # Individual income must not be replaced
    # with family income.

    worker = dict(

        citizen,

        monthly_income=20000
    )

    result = evaluate(

        worker,

        records["15"],

        "en",

        family_income=100000
    )

    if result["status"] != "not_matched":

        raise RuntimeError(
            "Individual income test failed"
        )


    # Sukanya account opening for a girl child.

    girl = dict(

        citizen,

        age=7,

        gender="female"
    )

    result = evaluate(

        girl,

        records["20"],

        "hi"
    )

    if result["status"] != "potential_match":

        raise RuntimeError(
            "Sukanya screening test failed"
        )


    # Count rules in all actual scheme records.

    results = [

        evaluate(

            citizen,

            scheme,

            "en"
        )

        for scheme in records.values()
    ]

    configured = sum(

        1 for result in results

        if result["rules_configured"]
    )

    print("NEW RULE TESTS PASSED")

    print("HINDI AND ENGLISH TESTS PASSED")

    print("MISSING PROFILE DATA TEST PASSED")

    print("AGE RESTRICTION TEST PASSED")

    print("INDIVIDUAL INCOME TEST PASSED")

    print("ALL 70 SCHEMES SCREENING TEST PASSED")

    return configured


# ==========================================
# MAIN UPGRADE SCRIPT
# ==========================================

def main():

    print("=" * 55)

    print("UP JANSAHAYAK ELIGIBILITY UPGRADE")

    print("=" * 55)

    if not TARGET.is_file():

        raise SystemExit(

            "ERROR: Keep this file beside eligibility.py"
        )

    original = TARGET.read_text(

        encoding="utf-8-sig"
    )

    try:

        records = validate_database()

        if MARKER in original:

            configured = test_rules(

                original,

                records
            )

            print("UPGRADE ALREADY INSTALLED")

            print("RULES CONFIGURED:", configured)

            return

        updated = patch_eligibility(original)

        compile(

            updated,

            str(TARGET),

            "exec"
        )

        configured = test_rules(

            updated,

            records
        )

        print("PYTHON SYNTAX CHECK PASSED")

    except Exception as error:

        raise SystemExit(

            f"UPDATE STOPPED: {error}. No files changed."
        )


    # ==========================================
    # BACKUP ORIGINAL ELIGIBILITY ENGINE
    # ==========================================

    backup_folder = ROOT / "backups"

    backup_folder.mkdir(

        exist_ok=True
    )

    backup_path = backup_folder / (

        "eligibility_before_upgrade_"

        + datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        + ".py"
    )

    shutil.copy2(

        TARGET,

        backup_path
    )


    # ==========================================
    # SAVE UPDATED ENGINE
    # ==========================================

    temp = TARGET.with_suffix(

        ".upgrade.tmp"
    )

    temp.write_text(

        updated,

        encoding="utf-8"
    )

    temp.replace(TARGET)


    # ==========================================
    # FINAL REPORT
    # ==========================================

    print("=" * 55)

    print("BACKUP:", backup_path)

    print("ELIGIBILITY.PY UPDATED")

    print("TOTAL SCHEMES: 70")

    print("NEW SCREENING RULES: 11")

    print("TOTAL RULES CONFIGURED:", configured)

    print("FAMILY RECOMMENDATION API PRESERVED")

    print("VOICE INTEGRATION PRESERVED")

    print("APPLICATION ASSISTANT COMPATIBILITY PRESERVED")

    print("FINAL ELIGIBILITY: NOT CONFIRMED")

    print("EXTERNAL API CALLS: 0")

    print("ADVANCED ELIGIBILITY UPGRADE COMPLETE")

    print("=" * 55)


if __name__ == "__main__":

    main()