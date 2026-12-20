from pathlib import Path
from datetime import datetime
from textwrap import dedent, indent

import re
import shutil


ROOT = Path(__file__).resolve().parent


# ================= UPDATED APPLICATIONS.PY =================

APPLICATIONS = '''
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
'''


# ================= GEMINI LIVE APPLICATION TOOLS =================

TOOLS = '''
{
    "name": "prepare_demo_application",

    "description": (
        "Prepare a preview of a local demo application. "
        "Use actual member number and scheme ID from database results. "
        "Does not save anything."
    ),

    "behavior": "BLOCKING",

    "parameters": {

        "type": "OBJECT",

        "properties": {

            "member_number": {
                "type": "INTEGER"
            },

            "scheme_id": {
                "type": "STRING"
            }
        },

        "required": [
            "member_number",
            "scheme_id"
        ]
    }
},

{
    "name": "confirm_demo_application",

    "description": (
        "Save the pending local demo draft only after "
        "the user explicitly agrees to the preview. "
        "Use confirmed=false to cancel. "
        "Never submits to government."
    ),

    "behavior": "BLOCKING",

    "parameters": {

        "type": "OBJECT",

        "properties": {

            "token": {
                "type": "STRING"
            },

            "confirmed": {
                "type": "BOOLEAN"
            }
        },

        "required": [
            "token",
            "confirmed"
        ]
    }
},
'''


# ================= LIVE TOOL HANDLERS =================

HANDLERS = '''
elif call.name == "prepare_demo_application":

    pending_application = None

    if not active_family_id:

        return {

            "found": False,

            "error": "Load a demo family first."
        }

    private, public = await asyncio.to_thread(

        prepare_voice_draft,

        active_family_id,

        args.get("member_number"),

        args.get("scheme_id"),

        database_language
    )

    token = uuid.uuid4().hex

    pending_application = {

        "token": token,

        "family_id": active_family_id,

        "private": private
    }

    public["confirmation_token"] = token

    print(

        "VOICE APPLICATION PREVIEW READY",

        flush=True
    )

    return public


elif call.name == "confirm_demo_application":

    pending = pending_application

    if not pending or args.get("token") != pending["token"]:

        return {

            "found": False,

            "error": "Prepare a new draft first."
        }

    if args.get("confirmed") is False:

        pending_application = None

        return {

            "found": True,

            "saved": False,

            "cancelled": True
        }

    if (
        args.get("confirmed") is not True
        or active_family_id != pending["family_id"]
    ):

        return {

            "found": False,

            "error": "Valid confirmation and family required."
        }

    # Consume confirmation token before saving.
    # Prevent repeated confirmation.

    pending_application = None

    result = await asyncio.to_thread(

        save_voice_draft,

        pending["family_id"],

        pending["private"]
    )

    print(

        "VOICE APPLICATION DRAFT SAVED",

        flush=True
    )

    return result
'''


# ================= VOICE APPLICATION SYSTEM PROMPT =================

PROMPT = '''

VOICE APPLICATION ASSISTANCE:

- You also have prepare_demo_application and
  confirm_demo_application tools.

- If the user asks to create a draft, load their
  agreed demo family first.

- Identify the member by its actual number and
  scheme by its actual ID from tool results.

- Ask if the member or scheme is ambiguous.
  Never guess IDs.

- Prepare an application preview.

- Explain the selected member, scheme,
  preliminary eligibility and pending documents.

- Missing document information does not mean
  that no documents are required.

- Clearly explain that this is a local demo draft,
  NOT a government application.

- Ask the user whether they want to save
  the preview.

- Wait for a subsequent explicit confirmation
  before calling confirm_demo_application
  with confirmed=true.

- Use the exact confirmation token returned
  by the preparation tool.

- Never read the internal token aloud.

- If the user cancels, call the confirmation
  tool with confirmed=false.

- If the selected member or scheme changes,
  prepare a new preview and ask again.

- Never claim that the application was saved
  unless the tool returns saved=true.

- Read the returned application ID and explain
  that its status is draft.

- Do not request real personal information.

- Do not mark documents as completed
  using voice conversation.

- Never claim that a real government
  application has been submitted.

- Do not invent application tracking status.

- Refer the user to the existing Track Application
  screen for application tracking.

- Speak in the user's selected language.

'''


# ================= SAFE CODE REPLACEMENT =================

def replace_once(text, old, new):

    if text.count(old) != 1:

        raise ValueError(

            "Expected exactly one anchor: "

            + old[:80]
        )

    return text.replace(
        old,
        new,
        1
    )


def insert_before(text, anchor, code):

    pattern = (

        r"(?m)^([ \t]*)"

        + re.escape(anchor)

        + r"[ \t]*$"
    )

    matches = list(
        re.finditer(pattern, text)
    )

    if len(matches) != 1:

        raise ValueError(

            "Expected exactly one anchor: "

            + anchor
        )

    match = matches[0]

    block = indent(

        dedent(code).strip(),

        match.group(1)
    )

    return (

        text[:match.start()]

        + block

        + "\n\n"

        + text[match.start():]
    )


# ================= AUTOMATIC APP.PY UPDATE =================

def patch_app(text):

    text = replace_once(

        text,

        "from applications import application_api",

        "from applications import "
        "(application_api, prepare_voice_draft, save_voice_draft)"
    )

    text = replace_once(

        text,

        "FAMILY ID PERSONALIZED RECOMMENDATIONS:",

        PROMPT + "FAMILY ID PERSONALIZED RECOMMENDATIONS:"
    )

    text, count = re.subn(

        r"(?m)^        active_family_id = None[ \t]*$",

        "        active_family_id = None\n"
        "        pending_application = None",

        text
    )

    if count != 1:

        raise ValueError(
            "Expected one live session family state"
        )

    text = replace_once(

        text,

        "nonlocal active_family_id",

        "nonlocal active_family_id, pending_application"
    )

    text = insert_before(

        text,

        "# TOOL 2: FAMILY ID RECOMMENDATIONS",

        TOOLS
    )

    text = insert_before(

        text,

        'elif call.name == "get_family_scheme_recommendations":',

        HANDLERS
    )

    text = replace_once(

        text,

        'elif call.name == "get_family_scheme_recommendations":',

        'elif call.name == "get_family_scheme_recommendations":'
        '\n\n'
        '                        pending_application = None'
    )

    if 'pending_application = None\n' not in text:

        raise ValueError(
            "Missing pending state"
        )

    return text


# ================= MAIN UPGRADE =================

def main():

    app_path = ROOT / "app.py"

    application_path = ROOT / "applications.py"

    if (
        not app_path.is_file()
        or not application_path.is_file()
    ):

        raise SystemExit(

            "Keep this script inside backend "
            "beside app.py and applications.py"
        )

    original = app_path.read_text(
        encoding="utf-8-sig"
    )

    if '"name": "prepare_demo_application"' in original:

        print(
            "Voice application tool already installed."
        )

        print(
            "No changes made."
        )

        return


    # ================= VALIDATE UPDATED CODE =================

    try:

        updated = patch_app(
            original
        )

        compile(

            updated,

            str(app_path),

            "exec"
        )

        compile(

            APPLICATIONS,

            str(application_path),

            "exec"
        )

    except (ValueError, SyntaxError) as error:

        raise SystemExit(

            f"Update stopped: {error}. No files changed."
        )


    # ================= AUTOMATIC BACKUP =================

    backup = ROOT / (

        "voice_application_backup_"

        + datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )
    )

    backup.mkdir()

    for path in (
        app_path,
        application_path
    ):

        shutil.copy2(

            path,

            backup / path.name
        )


    # ================= WRITE UPDATED FILES =================

    try:

        for path, code in (

            (
                application_path,
                APPLICATIONS
            ),

            (
                app_path,
                updated
            )
        ):

            temp = path.with_suffix(
                ".upgrade.tmp"
            )

            temp.write_text(

                code,

                encoding="utf-8"
            )

            temp.replace(
                path
            )

    except Exception:

        for path in (

            app_path,

            application_path
        ):

            shutil.copy2(

                backup / path.name,

                path
            )

        raise


    # ================= SUCCESS OUTPUT =================

    print("=" * 50)

    print("BACKUP:", backup)

    print("APPLICATIONS.PY UPDATED")

    print("APP.PY UPDATED")

    print("PYTHON SYNTAX CHECK PASSED")

    print("VOICE APPLICATION PREVIEW ENABLED")

    print("VOICE APPLICATION CONFIRMATION ENABLED")

    print("VOICE APPLICATION UPGRADE COMPLETE")

    print("=" * 50)


if __name__ == "__main__":

    main()