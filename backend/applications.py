
import re

from flask import Blueprint, request, jsonify

from database import (
    get_citizen,
    create_application
)

from eligibility import recommend_family


application_api = Blueprint(
    "application_api",
    __name__
)

DEMO_FAMILY_ID = "DEMO-FAM-001"


# ================= APPLICATION OPTIONS =================

def get_options(language="en", family_id=DEMO_FAMILY_ID):

    if not isinstance(family_id, str):
        return []

    if not re.fullmatch(
        r"DEMO-FAM-[0-9]{3}",
        family_id
    ):
        return []

    family = recommend_family(
        family_id,
        language
    )

    if not family or not family.get("demo_mode"):
        return []

    members = []

    for index, member in enumerate(
        family["recommendations"], 1
    ):

        citizen = get_citizen(
            member["citizen_id"]
        )

        if not citizen:
            continue

        fields = (
            "citizen_id",
            "name",
            "age",
            "gender",
            "category",
            "occupation",
            "education",
            "district",
            "state",
            "annual_income"
        )

        profile = {
            key: citizen.get(key)
            for key in fields
        }

        members.append({

            "member_number": index,

            "profile": profile,

            "schemes": (
                member["potential_matches"]
                + member["needs_verification"]
            )
        })

    return members


# ================= DOCUMENT CHECKLIST =================

def get_documents(scheme):

    documents = scheme.get(
        "documents", []
    )

    if isinstance(documents, str):

        documents = [documents]

    if not isinstance(documents, list):

        return []

    return list(dict.fromkeys(
        str(d)
        for d in documents
        if d
    ))


# ================= BUILD APPLICATION DRAFT =================

def build_draft(
    family_id,
    citizen_id,
    scheme_id,
    language="en",
    checked=None
):

    if not isinstance(citizen_id, (str, int)) or isinstance(citizen_id, bool):

        raise ValueError(
            "Invalid citizen ID"
        )

    for member in get_options(
        language,
        family_id
    ):

        profile = member["profile"]

        if str(profile["citizen_id"]) != str(citizen_id):

            continue

        for scheme in member["schemes"]:

            if str(scheme["scheme_id"]) != str(scheme_id):

                continue

            required = get_documents(
                scheme
            )

            completed = [

                d for d in required

                if d in (checked or [])
            ]

            return {

                "family_id": family_id,

                "citizen_profile": profile,

                "scheme_id": str(scheme_id),

                "scheme_name":
                    scheme["scheme_name"],

                "eligibility_status":
                    scheme["status"],

                "required_documents":
                    required,

                "completed_documents":
                    completed,

                "pending_documents": [

                    d for d in required

                    if d not in completed
                ],

                "documents_available":
                    bool(required),

                "documents_note":
                    "Missing document information does not mean no documents are required.",

                "verification_required":
                    scheme.get("verification_required", []),

                "rules_configured":
                    scheme.get("rules_configured", False),

                "official_website":
                    scheme.get("official_website", ""),

                "demo_mode": True,

                "government_submission": False,

                "final_eligibility_confirmed": False
            }

    raise LookupError(
        "Invalid demo citizen or scheme, or scheme not matched"
    )


# ================= SAVE APPLICATION =================

def persist_draft(form):

    application_id = create_application(

        form["citizen_profile"]["citizen_id"],

        form["scheme_id"],

        form
    )

    if not application_id:

        raise RuntimeError(
            "Database did not return an application ID"
        )

    print(

        "Application draft created:",

        application_id,

        flush=True
    )

    return application_id


# ================= VOICE APPLICATION PREVIEW =================

def prepare_voice_draft(
    family_id,
    member_number,
    scheme_id,
    language="hi"
):

    if (
        isinstance(member_number, bool)
        or not isinstance(member_number, int)
        or member_number < 1
    ):

        raise ValueError(
            "Select a valid demo member number"
        )

    if (
        not isinstance(scheme_id, (str, int))
        or isinstance(scheme_id, bool)
    ):

        raise ValueError(
            "Invalid scheme ID"
        )

    for member in get_options(
        language,
        family_id
    ):

        if member["member_number"] != member_number:

            continue

        citizen_id = member["profile"]["citizen_id"]

        form = build_draft(

            family_id,

            citizen_id,

            scheme_id,

            language
        )

        # Private information stays on the server.

        private = {

            "citizen_id": citizen_id,

            "scheme_id": str(scheme_id),

            "language": language
        }

        public = {

            key: form[key]

            for key in (

                "scheme_name",

                "eligibility_status",

                "pending_documents",

                "documents_available",

                "documents_note",

                "verification_required",

                "rules_configured",

                "official_website",

                "demo_mode",

                "government_submission",

                "final_eligibility_confirmed"
            )
        }

        public.update({

            "found": True,

            "member_number": member_number,

            "saved": False,

            "confirmation_required": True
        })

        return private, public

    raise LookupError(
        "Demo member not found"
    )


# ================= CONFIRMED VOICE APPLICATION =================

def save_voice_draft(family_id, private):

    form = build_draft(

        family_id,

        private["citizen_id"],

        private["scheme_id"],

        private["language"]
    )

    application_id = persist_draft(
        form
    )

    return {

        "found": True,

        "saved": True,

        "application_id": application_id,

        "application_status": "draft",

        "scheme_name": form["scheme_name"],

        "demo_mode": True,

        "government_submission": False,

        "final_eligibility_confirmed": False
    }


# ================= EXISTING APPLICATION OPTIONS API =================

@application_api.route(
    "/api/applications/options",
    methods=["GET"]
)
def application_options():

    language = (

        "hi"

        if request.args.get("language") == "hi"

        else "en"
    )

    return jsonify({

        "status": "success",

        "family_id": DEMO_FAMILY_ID,

        "demo_mode": True,

        "members": get_options(language)
    })


# ================= EXISTING APPLICATION CREATION API =================

@application_api.route(
    "/api/applications",
    methods=["POST"]
)
def generate_application():

    data = request.get_json(
        silent=True
    )

    if not isinstance(data, dict):

        return jsonify(

            status="error",

            error="Invalid request"

        ), 400

    checked = data.get(
        "completed_documents", []
    )

    if not isinstance(checked, list):

        return jsonify(

            status="error",

            error="Invalid document checklist"

        ), 400

    language = (

        "hi"

        if data.get("language") == "hi"

        else "en"
    )

    try:

        form = build_draft(

            DEMO_FAMILY_ID,

            data.get("citizen_id"),

            data.get("scheme_id", ""),

            language,

            checked
        )

        application_id = persist_draft(
            form
        )

    except ValueError as error:

        return jsonify(

            status="error",

            error=str(error)

        ), 400

    except LookupError as error:

        return jsonify(

            status="error",

            error=str(error)

        ), 404

    except Exception:

        return jsonify(

            status="error",

            error="Unable to save local draft"

        ), 500

    return jsonify(

        status="success",

        application_id=application_id,

        application_status="draft",

        data=form,

        message="Demo application draft saved successfully"

    ), 201


# ================= MODULE TEST =================

if __name__ == "__main__":

    members = get_options()

    print(
        "DEMO MEMBERS:",
        len(members)
    )

    print(

        "APPLICATION MODULE READY"

        if members

        else "DEMO FAMILY NOT FOUND"
    )
