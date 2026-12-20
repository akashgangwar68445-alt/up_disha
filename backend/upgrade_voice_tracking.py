from pathlib import Path
from datetime import datetime
from textwrap import dedent, indent

import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent

APP_PATH = ROOT / "app.py"


# ================= TRACKING ENGINE =================

HELPER = '''
# ================= VOICE TRACKING ENGINE =================

def voice_track_application(application_id, family_id, language="hi"):

    if family_id != "DEMO-FAM-001":

        return {
            "found": False,
            "error": "Load demo family DEMO-FAM-001 first."
        }

    if not isinstance(application_id, str):

        return {
            "found": False,
            "error": "Invalid application ID."
        }

    application_id = application_id.strip()

    if not re.fullmatch(
        r"[A-Za-z0-9_-]{1,128}",
        application_id
    ):

        return {
            "found": False,
            "error": "Invalid application ID format."
        }

    # Use the existing local tracking API.
    # No external API or government request.

    with app.test_client() as client:

        response = client.post(

            "/api/applications/track",

            json={
                "application_id": application_id,
                "language": language
            }
        )

        data = response.get_json(silent=True)

    if response.status_code == 404:

        return {
            "found": False,
            "error": "Demo application not found."
        }

    if (
        response.status_code != 200
        or not isinstance(data, dict)
    ):

        return {
            "found": False,
            "error": "Local tracking service unavailable."
        }

    record = data.get("application")

    if not isinstance(record, dict):

        return {
            "found": False,
            "error": "Unexpected tracking response."
        }

    # Verify that the returned application is a demo.

    demo = record.get(
        "demo_mode",
        data.get("demo_mode")
    )

    submitted = record.get(
        "government_submission",
        data.get("government_submission")
    )

    if demo is not True or submitted is not False:

        return {
            "found": False,
            "error": "Only local demo applications can be tracked."
        }

    returned_id = record.get(
        "application_id"
    )

    if returned_id is not None:

        if str(returned_id) != application_id:

            return {
                "found": False,
                "error": "Application ID mismatch."
            }

    form = record.get(
        "form_data", {}
    )

    if isinstance(form, str):

        try:
            form = json.loads(form)

        except ValueError:
            form = {}

    if not isinstance(form, dict):
        form = {}

    record_family = (
        record.get("family_id")
        or form.get("family_id")
    )

    if record_family and record_family != family_id:

        return {
            "found": False,
            "error": "Application does not belong to this demo family."
        }

    status = (
        record.get("application_status")
        or record.get("status")
    )

    if not isinstance(status, str) or not status.strip():

        return {
            "found": False,
            "error": "Application status unavailable."
        }

    if status.casefold() in (
        "success", "error", "unknown"
    ):

        return {
            "found": False,
            "error": "Application status unavailable."
        }

    pending = record.get(
        "pending_documents",
        form.get("pending_documents")
    )

    if not isinstance(pending, list):

        pending = None

    else:

        pending = [
            item for item in pending
            if isinstance(item, str)
        ]

    result = {

        "found": True,

        "application_id": application_id,

        "application_status": status,

        "scheme_name": (
            record.get("scheme_name")
            or form.get("scheme_name")
        ),

        "pending_documents": pending,

        "pending_documents_available":
            pending is not None,

        "demo_mode": True,

        "government_submission": False,

        "disclaimer": (
            "This is the locally stored demo application status. "
            "No government application has been submitted."
        )
    }

    print(

        "VOICE TRACKING SUCCESS",

        flush=True
    )

    return result


'''


# ================= GEMINI TRACKING TOOL =================

TOOL = '''
{
    "name": "track_demo_application",

    "description": (
        "Read the actual status of a locally stored "
        "demo application using its application ID. "
        "Never submits or modifies an application."
    ),

    "behavior": "BLOCKING",

    "parameters": {

        "type": "OBJECT",

        "properties": {

            "application_id": {

                "type": "STRING",

                "description": (
                    "Exact application ID provided by "
                    "the user or returned by a successful "
                    "demo application saving tool."
                )
            }
        },

        "required": [
            "application_id"
        ]
    }
},
'''


# ================= LIVE TOOL HANDLER =================

HANDLER = '''
elif call.name == "track_demo_application":

    if not active_family_id:

        return {

            "found": False,

            "error": "Load a demo family first."
        }

    print(

        "VOICE TRACKING REQUEST RECEIVED",

        flush=True
    )

    result = await asyncio.to_thread(

        voice_track_application,

        args.get("application_id", ""),

        active_family_id,

        database_language
    )

    return result
'''


# ================= LIVE AI INSTRUCTIONS =================

PROMPT = '''

VOICE APPLICATION TRACKING:

- You have access to the track_demo_application tool.

- Use it whenever the user asks for the status
  of a locally saved demo application.

- Load the agreed demo family first.

- Tracking currently supports DEMO-FAM-001.

- Ask for the exact application ID when necessary.

- If an application was successfully saved earlier
  in this conversation, remember its returned ID.

- Never invent an application ID.

- Always call the tracking tool before reporting
  an application status.

- Explain the returned status in the user's
  selected language or regional dialect.

- Explain pending documents when available.

- If pending document information is unavailable,
  clearly say so.

- If the application does not exist, explain
  that it could not be found.

- Never invent approval, rejection, payment,
  processing dates or government verification.

- Never claim that a government application
  has been submitted.

- Explain that tracking applies only to a
  locally stored demonstration application.

- Tracking must not create or modify an application.

- Do not request real Aadhaar, bank details,
  OTPs or government Family IDs.

- Never speak internal tool names aloud.

'''


# ================= SAFE CODE INSERTION =================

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

            "Expected one anchor: "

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


# ================= AUTOMATIC UPDATE =================

def main():

    if not APP_PATH.is_file():

        raise SystemExit(
            "Keep this script inside backend."
        )

    tracking_path = ROOT / "tracking.py"

    if not tracking_path.is_file():

        raise SystemExit(
            "tracking.py not found. No files changed."
        )

    tracking_code = tracking_path.read_text(
        encoding="utf-8-sig"
    )

    if "/api/applications/track" not in tracking_code:

        raise SystemExit(
            "Existing tracking endpoint differs. "
            "No files changed."
        )

    original = APP_PATH.read_text(
        encoding="utf-8-sig"
    )

    # Complete the previous application upgrade
    # automatically if it has not been installed.

    if '"name": "prepare_demo_application"' not in original:

        previous_upgrade = (
            ROOT / "upgrade_voice_applications.py"
        )

        if not previous_upgrade.is_file():

            raise SystemExit(
                "Previous application upgrade not found."
            )

        print(
            "Installing previous voice application upgrade..."
        )

        subprocess.run(

            [sys.executable, str(previous_upgrade)],

            check=True,

            cwd=ROOT
        )

        original = APP_PATH.read_text(
            encoding="utf-8-sig"
        )

        if '"name": "prepare_demo_application"' not in original:

            raise SystemExit(
                "Previous application upgrade incomplete."
            )

    if '"name": "track_demo_application"' in original:

        print(
            "VOICE TRACKING ALREADY INSTALLED"
        )

        return

    try:

        updated = insert_before(

            original,

            "# ================= LIVE VOICE API =================",

            HELPER
        )

        updated = insert_before(

            updated,

            "# TOOL 2: FAMILY ID RECOMMENDATIONS",

            TOOL
        )

        updated = insert_before(

            updated,

            'elif call.name == "get_family_scheme_recommendations":',

            HANDLER
        )

        # Remove older instructions that only
        # direct users to the tracking screen.

        updated = updated.replace(

            "- Refer the user to the existing Track Application\n"
            "  screen for application tracking.",

            ""
        )

        updated = updated.replace(

            "Refer to the existing Track Application screen for later tracking.",

            ""
        )

        anchor = (
            "FAMILY ID PERSONALIZED RECOMMENDATIONS:"
        )

        if updated.count(anchor) != 1:

            raise ValueError(
                "Family instruction section not found."
            )

        updated = updated.replace(

            anchor,

            PROMPT + "\n" + anchor,

            1
        )

        # Check Python syntax before changing app.py.

        compile(

            updated,

            str(APP_PATH),

            "exec"
        )

    except (SyntaxError, ValueError) as error:

        raise SystemExit(

            f"Tracking update stopped: {error}. "
            "No tracking changes saved."
        )

    # ================= AUTOMATIC BACKUP =================

    backup = ROOT / (

        "voice_tracking_backup_"

        + datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )
    )

    backup.mkdir()

    shutil.copy2(

        APP_PATH,

        backup / "app.py"
    )

    temp = APP_PATH.with_suffix(
        ".tracking.tmp"
    )

    temp.write_text(

        updated,

        encoding="utf-8"
    )

    temp.replace(APP_PATH)

    print("=" * 50)

    print("BACKUP CREATED:", backup)

    print("APP.PY UPDATED")

    print("PYTHON SYNTAX CHECK PASSED")

    print("VOICE APPLICATION TRACKING CONFIGURED")

    print("LOCAL TRACKING API CONNECTED IN CODE")

    print("NO NEW EXTERNAL API REQUIRED")

    print("VOICE TRACKING UPGRADE COMPLETE")

    print("=" * 50)


if __name__ == "__main__":

    main()