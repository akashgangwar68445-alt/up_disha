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


# ============== AVAILABLE APPLICATIONS ==============

def get_options(language="en"):

    family = recommend_family(
        DEMO_FAMILY_ID,
        language
    )

    if not family:
        return []

    members = []

    for member in family["recommendations"]:

        citizen = get_citizen(
            member["citizen_id"]
        )

        if not citizen:
            continue

        schemes = (
            member["potential_matches"]
            + member["needs_verification"]
        )

        profile = {
            "citizen_id": citizen["citizen_id"],
            "name": citizen["name"],
            "age": citizen["age"],
            "gender": citizen["gender"],
            "category": citizen["category"],
            "occupation": citizen["occupation"],
            "education": citizen["education"],
            "district": citizen["district"],
            "state": citizen["state"],
            "annual_income": citizen["annual_income"]
        }

        members.append({
            "profile": profile,
            "schemes": schemes
        })

    return members


# ============== DOCUMENT CHECKLIST ==============

def get_documents(scheme):

    documents = scheme.get("documents", [])

    if isinstance(documents, str):
        documents = [documents]

    if not isinstance(documents, list):
        return []

    return [
        str(document)
        for document in documents
        if document
    ]


# ============== GET APPLICATION OPTIONS ==============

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


# ============== CREATE APPLICATION DRAFT ==============

@application_api.route(
    "/api/applications",
    methods=["POST"]
)
def generate_application():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "error": "Invalid request"
        }), 400

    citizen_id = data.get("citizen_id")

    scheme_id = str(
        data.get("scheme_id", "")
    )

    language = (
        "hi"
        if data.get("language") == "hi"
        else "en"
    )

    checked = data.get(
        "completed_documents", []
    )

    if not isinstance(checked, list):
        return jsonify({
            "status": "error",
            "error": "Invalid document checklist"
        }), 400

    selected_member = None
    selected_scheme = None

    for member in get_options(language):

        if member["profile"]["citizen_id"] != citizen_id:
            continue

        selected_member = member

        for scheme in member["schemes"]:

            if str(scheme["scheme_id"]) == scheme_id:

                selected_scheme = scheme

                break

        break

    if not selected_member or not selected_scheme:

        return jsonify({
            "status": "error",
            "error": "Invalid demo citizen or scheme"
        }), 404

    profile = selected_member["profile"]

    required_documents = get_documents(
        selected_scheme
    )

    completed_documents = [
        document
        for document in required_documents
        if document in checked
    ]

    pending_documents = [
        document
        for document in required_documents
        if document not in completed_documents
    ]

    form_data = {

        "family_id": DEMO_FAMILY_ID,

        "citizen_profile": profile,

        "scheme_id": scheme_id,

        "scheme_name":
            selected_scheme["scheme_name"],

        "eligibility_status":
            selected_scheme["status"],

        "required_documents":
            required_documents,

        "completed_documents":
            completed_documents,

        "pending_documents":
            pending_documents,

        "official_website":
            selected_scheme.get(
                "official_website", ""
            ),

        "demo_mode": True,

        "government_submission": False

    }

    application_id = create_application(

        citizen_id,

        scheme_id,

        form_data

    )

    print(
        "Application draft created:",
        application_id
    )

    return jsonify({

        "status": "success",

        "application_id": application_id,

        "application_status": "draft",

        "data": form_data,

        "message":
            "Demo application draft saved successfully"

    }), 201


# ============== MODULE TEST ==============

if __name__ == "__main__":

    import json

    print(json.dumps(
        get_options(),
        indent=4,
        ensure_ascii=False
    ))

    print("APPLICATION MODULE READY")