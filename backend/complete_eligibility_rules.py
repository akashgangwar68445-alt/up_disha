import ast
import json
import math
import re
import shutil

from pathlib import Path
from datetime import datetime
from textwrap import indent


ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "eligibility.py"
DATA = ROOT / "data" / "schemes.json"

MARKER = "# CATALOGUE SCREENING V3"

ANCHOR = "# ============== OTHER GOVERNMENT SCHEMES =============="


# ==========================================
# REMAINING 46 SCHEME SCREENING RULES
# ==========================================

ROWS = [
    (12, "svanidhi", "street_vendor",
     "Street vending activity",
     "रेहड़ी पटरी का कार्य", "vendor", False),

    (13, "mudra", "business_finance_needed",
     "Micro enterprise financing need",
     "सूक्ष्म व्यवसाय ऋण की आवश्यकता", "", False),

    (21, "matru vandana", "maternity_beneficiary",
     "Potential maternity beneficiary",
     "संभावित मातृत्व लाभार्थी", "", False),

    (22, "janani suraksha", "maternity_beneficiary",
     "Potential maternity beneficiary",
     "संभावित मातृत्व लाभार्थी", "", False),

    (23, "national family benefit", "primary_earner_deceased",
     "Death of primary family earner",
     "परिवार के मुख्य कमाने वाले की मृत्यु", "", True),

    (25, "odop training", "odop_artisan",
     "District ODOP product activity",
     "जिले के ओडीओपी उत्पाद का कार्य", "", True),

    (26, "apprenticeship", "seeking_apprenticeship",
     "Seeking apprenticeship training",
     "अप्रेंटिसशिप प्रशिक्षण की आवश्यकता", "", False),

    (28, "soil health", "cultivates_land",
     "Cultivating agricultural land",
     "कृषि भूमि पर खेती", "farmer", False),

    (29, "national agriculture market", "agricultural_produce_seller",
     "Agricultural produce selling activity",
     "कृषि उपज बेचने का कार्य", "", False),

    (30, "surya ghar", "residential_rooftop_solar_interest",
     "Residential rooftop solar requirement",
     "घरेलू छत पर सौर ऊर्जा की आवश्यकता", "", False),

    (31, "widow pension", "widow_status",
     "Widow status recorded",
     "विधवा स्थिति दर्ज है", "widow", True),

    (33, "yuva swarojgar", "planning_new_enterprise",
     "Planning a new enterprise",
     "नया उद्यम स्थापित करने की योजना", "", True),

    (34, "vishwakarma shram samman", "traditional_artisan",
     "Artisan or covered trade activity",
     "कारीगर या संबंधित व्यवसाय", "artisan", True),

    (35, "odop margin", "odop_enterprise",
     "District ODOP enterprise",
     "जिले का ओडीओपी उद्यम", "", True),

    (36, "odop marketing", "odop_enterprise",
     "District ODOP enterprise",
     "जिले का ओडीओपी उद्यम", "", True),

    (38, "training sc st", "seeking_skill_training",
     "Skill training requirement for SC/ST applicant",
     "अनुसूचित जाति या जनजाति आवेदक का प्रशिक्षण",
     "scst", True),

    (39, "training obc", "seeking_skill_training",
     "Skill training requirement for OBC applicant",
     "अन्य पिछड़ा वर्ग आवेदक का प्रशिक्षण",
     "obc", True),

    (40, "hastshilp kaushal", "handicraft_artisan",
     "Handicraft artisan activity",
     "हस्तशिल्प कारीगरी का कार्य", "", True),

    (41, "technical upgradation", "micro_small_enterprise",
     "Micro or small enterprise",
     "सूक्ष्म या लघु उद्यम", "", True),

    (42, "udyamee durghatana", "micro_entrepreneur",
     "Micro entrepreneur profile",
     "सूक्ष्म उद्यमी प्रोफाइल", "", True),

    (43, "handicrafts pension", "handicraft_artisan",
     "Handicraft artisan profile",
     "हस्तशिल्प कारीगर प्रोफाइल", "", True),

    (44, "nandini krishak", "dairy_project_planned",
     "Dairy project planned",
     "डेयरी परियोजना की योजना", "dairy", True),

    (45, "mini nandini", "dairy_project_planned",
     "Dairy project planned",
     "डेयरी परियोजना की योजना", "dairy", True),

    (46, "swadeshi gau", "indigenous_cattle_purchase_planned",
     "Indigenous cattle purchase planned",
     "देशी गाय खरीदने की योजना", "", True),

    (47, "pragatisheel pashupalak", "indigenous_dairy_cattle_owner",
     "Indigenous dairy cattle ownership",
     "देशी दुधारू गाय का स्वामित्व", "", True),

    (48, "krishak durghatna", "farm_household_accident_claim",
     "Agricultural household accident claim",
     "कृषक परिवार का दुर्घटना दावा", "", True),

    (49, "bocw matritva", "bocw_maternity_household",
     "Construction worker household maternity or child benefit",
     "निर्माण श्रमिक परिवार में मातृत्व या शिशु लाभ",
     "", True),

    (50, "bocw sant ravidas", "bocw_student_dependent",
     "Student dependent of construction worker",
     "निर्माण श्रमिक का विद्यार्थी आश्रित", "", True),

    (51, "bocw atal awasiya", "residential_school_applicant",
     "Residential school applicant profile",
     "आवासीय विद्यालय आवेदक प्रोफाइल", "", True),

    (52, "bocw kanya vivah", "bocw_marriage_assistance_needed",
     "Construction worker family marriage assistance request",
     "निर्माण श्रमिक परिवार की विवाह सहायता का अनुरोध",
     "", True),

    (53, "bocw gambhir bimari", "bocw_serious_illness_claim",
     "Construction worker household medical claim",
     "निर्माण श्रमिक परिवार का चिकित्सा सहायता दावा",
     "", True),

    (54, "bocw mahatma gandhi", "registered_bocw_worker",
     "Registered construction worker profile",
     "पंजीकृत निर्माण श्रमिक प्रोफाइल", "", True),

    (55, "bocw death disability", "bocw_death_disability_claim",
     "Construction worker death or disability claim",
     "निर्माण श्रमिक मृत्यु या दिव्यांगता दावा", "", True),

    (56, "bocw skill development", "bocw_training_applicant",
     "Construction worker training applicant",
     "निर्माण श्रमिक प्रशिक्षण आवेदक", "", True),

    (57, "interfaith marriage", "interfaith_marriage_award_requested",
     "Marriage incentive assistance requested",
     "विवाह प्रोत्साहन सहायता का अनुरोध", "", True),

    (58, "artificial limbs", "assistive_device_needed",
     "Assistive device need recorded",
     "सहायक उपकरण की आवश्यकता दर्ज है", "", True),

    (59, "adip", "assistive_device_needed",
     "Assistive device need recorded",
     "सहायक उपकरण की आवश्यकता दर्ज है", "", False),

    (60, "obc shadi anudan", "marriage_assistance_needed",
     "Marriage assistance request for OBC household",
     "पिछड़ा वर्ग परिवार के लिए विवाह सहायता अनुरोध",
     "obc", True),

    (61, "kusum", "solar_agriculture_project",
     "Agricultural solar project requirement",
     "कृषि सौर परियोजना की आवश्यकता", "", False),

    (62, "kisan credit card", "agricultural_credit_needed",
     "Agricultural or allied activity credit need",
     "कृषि या संबद्ध कार्य के लिए ऋण आवश्यकता",
     "farmer", False),

    (64, "matsya sampada", "fisheries_activity",
     "Fisheries or aquaculture activity",
     "मत्स्य पालन या जलीय कृषि कार्य", "fish", False),

    (65, "matsya kisan", "fisheries_activity",
     "Fisheries sector activity",
     "मत्स्य क्षेत्र का कार्य", "fish", False),

    (66, "means merit scholarship", "school_scholarship_applicant",
     "School scholarship applicant profile",
     "विद्यालय छात्रवृत्ति आवेदक प्रोफाइल", "", False),

    (67, "poshan", "school_meal_beneficiary",
     "School meal beneficiary profile",
     "विद्यालय भोजन लाभार्थी प्रोफाइल", "", False),

    (68, "national career service", "seeking_employment",
     "Employment assistance requirement",
     "रोजगार सहायता की आवश्यकता", "job", False),

    (69, "rural livelihoods", "rural_livelihood_support_needed",
     "Rural livelihood assistance requirement",
     "ग्रामीण आजीविका सहायता की आवश्यकता", "", False),
]


# ==========================================
# EXISTING 24 SCHEME RULES
# ==========================================

OLD_IDS = {
    str(i) for i in range(1, 12)
} | {
    "14", "15", "16", "17",
    "18", "19", "20", "24",
    "27", "32", "37", "63", "70"
}


# ==========================================
# OCCUPATION GROUPS
# ==========================================

GROUPS = {

    "vendor": (
        "street vendor",
        "street hawker",
        "hawker",
        "रेहड़ी वाला",
        "फेरीवाला"
    ),

    "farmer": (
        "farmer",
        "cultivator",
        "tenant farmer",
        "sharecropper",
        "agriculture",
        "किसान",
        "कृषक"
    ),

    "artisan": (
        "artisan",
        "carpenter",
        "blacksmith",
        "potter",
        "tailor",
        "barber",
        "mason",
        "कारीगर",
        "दर्जी",
        "बढ़ई"
    ),

    "dairy": (
        "dairy farmer",
        "livestock farmer",
        "dairy worker",
        "पशुपालक",
        "डेयरी किसान"
    ),

    "fish": (
        "fisher",
        "fisherman",
        "fish farmer",
        "fishery worker",
        "मछुआरा",
        "मत्स्य पालक"
    ),

    "job": (
        "unemployed",
        "job seeker",
        "बेरोजगार"
    )
}


# ==========================================
# NAME NORMALIZATION
# ==========================================

def norm(value):

    return re.sub(

        r"[^a-z0-9]+",

        " ",

        str(value or "").casefold()

    ).strip().replace(

        "swarozgar", "swarojgar"

    ).replace(

        "udyami", "udyamee"

    ).replace(

        "nandani", "nandini"

    )


# ==========================================
# SCHEME DATABASE VALIDATION
# ==========================================

def read_records():

    raw = json.loads(

        DATA.read_text(
            encoding="utf-8-sig"
        )
    )

    records = (

        raw.get("schemes")

        if isinstance(raw, dict)

        else raw
    )

    if (

        not isinstance(records, list)

        or len(records) != 70

        or not all(
            isinstance(s, dict)
            for s in records
        )
    ):

        raise ValueError(
            "Expected 70 scheme records"
        )

    by_id = {

        str(s.get("id")): s

        for s in records
    }

    if set(by_id) != {

        str(i) for i in range(1, 71)
    }:

        raise ValueError(
            "Scheme IDs must be 1 to 70, without duplicates"
        )

    if (

        len(ROWS) != 46

        or {str(r[0]) for r in ROWS}

        != set(by_id) - OLD_IDS
    ):

        raise ValueError(
            "Rule coverage mismatch"
        )

    for sid, tokens, *_ in ROWS:

        name = norm(

            by_id[str(sid)].get("name")
        )

        if not all(

            t in name.split()

            for t in norm(tokens).split()
        ):

            raise ValueError(

                f"Scheme identity mismatch: {sid}: {name}"
            )

    return by_id


# ==========================================
# PATCH ELIGIBILITY ENGINE
# ==========================================

def patch(original):

    if MARKER in original:

        return original

    if "# ADVANCED ELIGIBILITY RULES V2" not in original:

        raise ValueError(

            "First run the previous upgrade_eligibility.py (V2)"
        )

    matches = list(

        re.finditer(

            r"(?m)^([ \t]*)"

            + re.escape(ANCHOR)

            + r"[ \t]*$",

            original
        )
    )

    if len(matches) != 1:

        raise ValueError(

            "Original fallback section not found uniquely"
        )

    match = matches[0]

    mapping = {

        str(sid): (
            field, en, hi, group, up
        )

        for sid, _, field, en, hi, group, up in ROWS
    }

    block = (

        MARKER

        + "\n"

        + f"elif scheme_id in {tuple(mapping)!r}:\n"
    )

    block += (

        "    rules = "

        + repr(mapping)

        + "\n"
    )

    block += (

        "    groups = "

        + repr(GROUPS)

        + "\n"
    )

    block += '''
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
'''

    return (

        original[:match.start()]

        + indent(
            block.rstrip(),
            match.group(1)
        )

        + "\n\n"

        + original[match.start():]
    )


# ==========================================
# AUTOMATIC ENGINE TESTING
# ==========================================

def test(source, records):

    compile(
        source,
        str(TARGET),
        "exec"
    )

    tree = ast.parse(source)

    needed = {

        "normalize",
        "tr",
        "number",
        "flag",
        "localized",
        "evaluate_scheme"
    }

    nodes = [

        n for n in tree.body

        if isinstance(n, ast.FunctionDef)

        and n.name in needed
    ]

    if {

        n.name for n in nodes

    } != needed:

        raise ValueError(
            "Required engine functions missing"
        )

    namespace = {

        "re": re,

        "math": math
    }

    exec(

        compile(

            ast.fix_missing_locations(

                ast.Module(
                    body=nodes,
                    type_ignores=[]
                )
            ),

            "<local-test>",

            "exec"
        ),

        namespace
    )

    evaluate = namespace["evaluate_scheme"]

    for lang in ("en", "hi"):

        # Test all 70 schemes.

        for sid, scheme in records.items():

            result = evaluate(
                {},
                scheme,
                lang
            )

            if (

                not result.get("rules_configured")

                or result.get(
                    "final_eligibility_confirmed"
                ) is not False
            ):

                raise ValueError(

                    f"Coverage or safety check failed: {sid}/{lang}"
                )

            if result.get("status") != "needs_verification":

                raise ValueError(

                    f"Missing data must require verification: {sid}/{lang}"
                )


        # Street vendor test.

        result = evaluate(

            {"occupation": "street vendor"},

            records["12"],

            lang
        )

        if result["status"] != "potential_match":

            raise ValueError(
                "Street vendor screening test failed"
            )


        # OBC category test.

        result = evaluate(

            {
                "state": "Uttar Pradesh",
                "category": "OBC",
                "seeking_skill_training": True
            },

            records["39"],

            lang
        )

        if result["status"] != "potential_match":

            raise ValueError(
                "Category screening test failed"
            )


        # Missing category test.

        result = evaluate(

            {
                "state": "Uttar Pradesh",
                "seeking_skill_training": True
            },

            records["39"],

            lang
        )

        if result["status"] != "needs_verification":

            raise ValueError(
                "Missing category test failed"
            )


        # Conflicting profile information.

        result = evaluate(

            {
                "street_vendor": False,
                "occupation": "street vendor"
            },

            records["12"],

            lang
        )

        if result["status"] != "needs_verification":

            raise ValueError(
                "Conflicting profile test failed"
            )


        # Disability evidence test.

        result = evaluate(

            {"assistive_device_needed": True},

            records["59"],

            lang
        )

        if result["status"] != "needs_verification":

            raise ValueError(
                "Missing disability evidence test failed"
            )

    print(
        "SYNTAX, BILINGUAL, COVERAGE AND MISSING DATA TESTS PASSED"
    )


# ==========================================
# MAIN UPGRADE
# ==========================================

def main():

    try:

        records = read_records()

        original = TARGET.read_text(
            encoding="utf-8-sig"
        )

        updated = patch(original)

        test(
            updated,
            records
        )

        if updated != original:

            backup_dir = ROOT / "backups"

            backup_dir.mkdir(
                exist_ok=True
            )

            backup = backup_dir / (

                f"eligibility_before_v3_{datetime.now():%Y%m%d_%H%M%S_%f}.py"
            )

            shutil.copy2(
                TARGET,
                backup
            )

            temp = TARGET.with_suffix(
                ".v3.tmp"
            )

            temp.write_text(

                updated,

                encoding="utf-8"
            )

            temp.replace(TARGET)

            print(
                "BACKUP:",
                backup
            )

        else:

            print(
                "V3 ALREADY INSTALLED; TESTED AGAIN"
            )

        print("=" * 55)

        print("TOTAL SCHEMES: 70")

        print("ADDITIONAL RELEVANCE SCREENING RULES: 46")

        print("TOTAL CONFIGURED SCREENING: 70/70")

        print("FULL OFFICIAL ELIGIBILITY VERIFICATION: PENDING")

        print("EXTERNAL API CALLS: 0")

    except Exception as exc:

        raise SystemExit(

            f"UPGRADE STOPPED: {exc}"

        ) from exc


if __name__ == "__main__":

    main()