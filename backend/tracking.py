import json
import re
import os
import io
import base64

import qrcode

from flask import (
    Blueprint,
    request,
    jsonify,
    render_template_string,
    make_response,
    abort,
    url_for
)

from database import get_db


# ==========================================
# CONFIGURATION
# ==========================================

tracking_api = Blueprint(
    "tracking_api",
    __name__
)

DEMO_FAMILY_ID = "DEMO-FAM-001"

ID_PATTERN = r"APP-[a-fA-F0-9]{32}"


def valid_id(application_id):

    return (
        isinstance(application_id, str)
        and re.fullmatch(
            ID_PATTERN,
            application_id
        ) is not None
    )


# ==========================================
# FORMAT APPLICATION
# ==========================================

def format_application(row):

    application = dict(row)

    try:

        form_data = json.loads(
            application.get("form_data") or "{}"
        )

        if not isinstance(form_data, dict):

            form_data = {}

    except (ValueError, TypeError):

        form_data = {}

    application["form_data"] = form_data

    application["demo_mode"] = True

    application["government_submission"] = False

    aid = application.get("application_id", "")

    if valid_id(aid):

        application["receipt_url"] = (
            f"/demo/receipt/{aid}"
        )

        application["tracking_url"] = (
            f"/demo/track/{aid}"
        )

        application["qr_url"] = (
            f"/api/applications/qr/{aid}"
        )

        application["download_url"] = (
            f"/demo/receipt/{aid}/download"
        )

    return application


# ==========================================
# COMMON DATABASE QUERY
# ==========================================

BASE_QUERY = """

    SELECT
        applications.*,
        citizens.name AS citizen_name,
        schemes.name AS scheme_name

    FROM applications

    JOIN citizens
    ON applications.citizen_id =
       citizens.citizen_id

    JOIN families
    ON citizens.family_id =
       families.family_id

    JOIN schemes
    ON applications.scheme_id =
       schemes.scheme_id

    WHERE families.family_id = ?
    AND families.is_demo = 1

"""


# ==========================================
# APPLICATION HISTORY
# ==========================================

def get_history():

    with get_db() as conn:

        rows = conn.execute(

            BASE_QUERY
            + " ORDER BY applications.created_at DESC",

            (DEMO_FAMILY_ID,)

        ).fetchall()

    return [
        format_application(row)
        for row in rows
    ]


# ==========================================
# FIND APPLICATION
# ==========================================

def find_application(application_id):

    if not valid_id(application_id):

        return None

    with get_db() as conn:

        row = conn.execute(

            BASE_QUERY
            + " AND applications.application_id = ?",

            (
                DEMO_FAMILY_ID,
                application_id
            )

        ).fetchone()

    if row is None:

        return None

    return format_application(row)


# ==========================================
# HISTORY API
# ==========================================

@tracking_api.route(
    "/api/applications/history",
    methods=["GET"]
)
def application_history():

    applications = get_history()

    return jsonify({

        "status": "success",

        "demo_mode": True,

        "total": len(applications),

        "summary": {

            "total": len(applications),

            "drafts": sum(

                item["status"] == "draft"

                for item in applications
            )
        },

        "applications": applications
    })


# ==========================================
# EXISTING TRACKING API
# ==========================================

@tracking_api.route(
    "/api/applications/track",
    methods=["POST"]
)
def track_application():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "status": "error",
            "error": "Invalid request"

        }), 400

    application_id = data.get(
        "application_id", ""
    )

    if not isinstance(application_id, str):

        return jsonify({

            "status": "error",
            "error": "Invalid Application ID"

        }), 400

    application_id = application_id.strip()

    if not valid_id(application_id):

        return jsonify({

            "status": "error",
            "error": "Invalid Application ID format"

        }), 400

    application = find_application(
        application_id
    )

    if application is None:

        return jsonify({

            "status": "error",
            "error": "Application not found"

        }), 404

    return jsonify({

        "status": "success",

        "application": application,

        "demo_mode": True,

        "government_submission": False
    })


# ==========================================
# QR CODE GENERATION
# ==========================================

def tracking_link(application_id):

    base_url = (
        os.getenv("QR_PUBLIC_BASE_URL", "").strip().rstrip("/")
        or request.url_root.rstrip("/")
    )

    return base_url + url_for(

        "tracking_api.tracking_page",

        application_id=application_id
    )


def generate_qr(application_id):

    qr = qrcode.QRCode(

        version=None,

        error_correction=qrcode.constants.ERROR_CORRECT_M,

        box_size=8,

        border=4
    )

    qr.add_data(
        tracking_link(application_id)
    )

    qr.make(fit=True)

    image = qr.make_image(

        fill_color="black",

        back_color="white"
    )

    buffer = io.BytesIO()

    image.save(
        buffer,
        format="PNG"
    )

    return buffer.getvalue()


# ==========================================
# QR CODE API
# ==========================================

@tracking_api.route(
    "/api/applications/qr/<application_id>",
    methods=["GET"]
)
def application_qr(application_id):

    application = find_application(
        application_id
    )

    if application is None:

        return jsonify({

            "status": "error",

            "error": "Application not found"

        }), 404

    response = make_response(
        generate_qr(application_id)
    )

    response.headers["Content-Type"] = "image/png"

    response.headers["Cache-Control"] = "no-store"

    response.headers["Content-Disposition"] = (
        f'inline; filename="{application_id}-QR.png"'
    )

    return response


# ==========================================
# PUBLIC DEMO APPLICATION SUMMARY
# ==========================================

def public_summary(application):

    return {

        "application_id":
            application["application_id"],

        "scheme_name":
            application.get("scheme_name", ""),

        "status":
            application.get("status", "unknown"),

        "created_at":
            application.get("created_at", ""),

        "receipt_url":
            application.get("receipt_url", ""),

        "tracking_url":
            application.get("tracking_url", ""),

        "download_url":
            application.get("download_url", "")
    }


# ==========================================
# COMMON HTML STYLE
# ==========================================

STYLE = """

<style>

* {
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #172033;
    margin: 0;
    padding: 24px;
}

.container {
    max-width: 780px;
    margin: 25px auto;
    background: white;
    padding: 30px;
    border-radius: 14px;
    box-shadow: 0 5px 24px #00000012;
}

.header {
    text-align: center;
    border-bottom: 3px solid #15803d;
    padding-bottom: 18px;
}

h1 {
    color: #166534;
    margin-bottom: 8px;
}

h2 {
    color: #334155;
}

.field {
    padding: 15px 0;
    border-bottom: 1px solid #e2e8f0;
    overflow-wrap: anywhere;
}

.label {
    color: #64748b;
    font-size: 13px;
    display: block;
    margin-bottom: 7px;
}

.status {
    display: inline-block;
    padding: 8px 14px;
    color: #92400e;
    background: #fef3c7;
    border-radius: 8px;
    font-weight: bold;
}

.qr {
    text-align: center;
    margin: 25px 0;
}

.qr img {
    width: 220px;
    max-width: 100%;
}

.actions {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 22px;
}

.btn {
    display: inline-block;
    padding: 12px 18px;
    border: none;
    border-radius: 7px;
    background: #15803d;
    color: white;
    text-decoration: none;
    cursor: pointer;
    font-size: 14px;
}

.secondary {
    background: #334155;
}

.notice {
    background: #fff7ed;
    color: #9a3412;
    padding: 15px;
    border-radius: 8px;
    font-size: 14px;
    line-height: 1.6;
    margin-top: 25px;
}

.application-card {
    border: 1px solid #e2e8f0;
    padding: 18px;
    border-radius: 10px;
    margin: 15px 0;
    overflow-wrap: anywhere;
}

@media print {

    body {
        padding: 0;
        background: white;
    }

    .container {
        box-shadow: none;
        margin: 0;
    }

    .actions {
        display: none;
    }
}

</style>

"""


# ==========================================
# RECEIPT HTML TEMPLATE
# ==========================================

RECEIPT_TEMPLATE = """

<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1">

<title>JanSahayak Application Receipt</title>

""" + STYLE + """

</head>

<body>

<div class="container">

    <div class="header">

        <h1>UP जन सहायक</h1>

        <p>Vernacular Citizen Services Assistant</p>

        <h2>Demo Application Receipt</h2>

        <p>डेमो आवेदन रसीद</p>

    </div>

    <div class="field">

        <span class="label">
            Application ID / आवेदन संख्या
        </span>

        <strong>
            {{ app.application_id }}
        </strong>

    </div>

    <div class="field">

        <span class="label">
            Government Scheme / सरकारी योजना
        </span>

        {{ app.scheme_name }}

    </div>

    <div class="field">

        <span class="label">
            Status at receipt generation / स्थिति
        </span>

        <span class="status">
            {{ app.status | upper }}
        </span>

    </div>

    <div class="field">

        <span class="label">
            Created At / आवेदन बनाने की तिथि
        </span>

        {{ app.created_at }}

    </div>

    <div class="qr">

        <img
            src="data:image/png;base64,{{ qr_data }}"
            alt="Application tracking QR code"
        >

        <p>
            Scan QR code to track application
        </p>

        <p>
            आवेदन की स्थिति जानने के लिए स्कैन करें
        </p>

    </div>

    <div class="actions">

        <a class="btn"
           href="{{ tracking_url }}">
            Track Application
        </a>

        <button class="btn secondary"
                onclick="window.print()">
            Print / Save PDF
        </button>

        {% if not downloaded %}

        <a class="btn"
           href="{{ app.download_url }}">
            Download Receipt
        </a>

        {% endif %}

    </div>

    <div class="notice">

        DEMONSTRATION ONLY.

        This receipt is generated by the UP JanSahayak
        prototype. It is not an official government
        acknowledgment or proof of application submission.

        <br><br>

        यह केवल डेमो आवेदन रसीद है।
        वास्तविक सरकारी आवेदन जमा नहीं हुआ है।

    </div>

</div>

</body>
</html>

"""


# ==========================================
# TRACKING PAGE TEMPLATE
# ==========================================

TRACKING_TEMPLATE = """

<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1">

<title>Application Tracking</title>

""" + STYLE + """

</head>

<body>

<div class="container">

    <div class="header">

        <h1>UP जन सहायक</h1>

        <h2>Application Tracking</h2>

        <p>आवेदन की स्थिति</p>

    </div>

    <div class="field">

        <span class="label">Application ID</span>

        {{ app.application_id }}

    </div>

    <div class="field">

        <span class="label">Scheme</span>

        {{ app.scheme_name }}

    </div>

    <div class="field">

        <span class="label">Current Status</span>

        <span class="status">
            {{ app.status | upper }}
        </span>

    </div>

    <div class="field">

        <span class="label">Created At</span>

        {{ app.created_at }}

    </div>

    <div class="actions">

        <button class="btn"
                onclick="window.location.reload()">
            Refresh Status
        </button>

        <a class="btn secondary"
           href="{{ app.receipt_url }}">
            View Receipt
        </a>

    </div>

    <div class="notice">

        Status is retrieved from the local demo database.
        No government submission has been made.

        <br><br>

        यह स्थिति स्थानीय डेमो डेटाबेस से प्राप्त हुई है।

    </div>

</div>

</body>
</html>

"""


# ==========================================
# RECEIPT HISTORY TEMPLATE
# ==========================================

HISTORY_TEMPLATE = """

<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1">

<title>Application Receipts</title>

""" + STYLE + """

</head>

<body>

<div class="container">

    <div class="header">

        <h1>UP जन सहायक</h1>

        <h2>Application Receipts</h2>

        <p>Total Demo Applications: {{ applications | length }}</p>

    </div>

    {% for app in applications %}

        <div class="application-card">

            <h3>{{ app.scheme_name }}</h3>

            <p>{{ app.application_id }}</p>

            <span class="status">
                {{ app.status | upper }}
            </span>

            <div class="actions">

                <a class="btn"
                   href="{{ app.receipt_url }}">
                    View Receipt
                </a>

                <a class="btn secondary"
                   href="{{ app.tracking_url }}">
                    Track
                </a>

                <a class="btn"
                   href="{{ app.download_url }}">
                    Download
                </a>

            </div>

        </div>

    {% else %}

        <p>No demo applications saved yet.</p>

        <p>Create an application using JanSahayak first.</p>

    {% endfor %}

    <div class="notice">

        Demonstration application records only.

    </div>

</div>

</body>
</html>

"""


# ==========================================
# HTML RESPONSE HELPER
# ==========================================

def html_response(html):

    response = make_response(html)

    response.headers["Content-Type"] = (
        "text/html; charset=utf-8"
    )

    response.headers["Cache-Control"] = "no-store"

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["Referrer-Policy"] = "no-referrer"

    return response


# ==========================================
# RECEIPT PAGE
# ==========================================

@tracking_api.route(
    "/demo/receipt/<application_id>",
    methods=["GET"]
)
def receipt_page(application_id):

    application = find_application(application_id)

    if application is None:

        abort(404)

    qr_data = base64.b64encode(

        generate_qr(application_id)

    ).decode("ascii")

    html = render_template_string(

        RECEIPT_TEMPLATE,

        app=public_summary(application),

        qr_data=qr_data,

        tracking_url=tracking_link(application_id),

        downloaded=False
    )

    return html_response(html)


# ==========================================
# DOWNLOAD RECEIPT
# ==========================================

@tracking_api.route(
    "/demo/receipt/<application_id>/download",
    methods=["GET"]
)
def download_receipt(application_id):

    application = find_application(application_id)

    if application is None:

        abort(404)

    qr_data = base64.b64encode(

        generate_qr(application_id)

    ).decode("ascii")

    html = render_template_string(

        RECEIPT_TEMPLATE,

        app=public_summary(application),

        qr_data=qr_data,

        tracking_url=tracking_link(application_id),

        downloaded=True
    )

    response = html_response(html)

    response.headers["Content-Disposition"] = (

        f'attachment; filename="{application_id}-receipt.html"'
    )

    return response


# ==========================================
# QR TRACKING PAGE
# ==========================================

@tracking_api.route(
    "/demo/track/<application_id>",
    methods=["GET"]
)
def tracking_page(application_id):

    application = find_application(application_id)

    if application is None:

        abort(404)

    html = render_template_string(

        TRACKING_TEMPLATE,

        app=public_summary(application)
    )

    return html_response(html)


# ==========================================
# ALL APPLICATION RECEIPTS PAGE
# ==========================================

@tracking_api.route(
    "/demo/receipts",
    methods=["GET"]
)
def receipts_page():

    applications = [

        public_summary(app)

        for app in get_history()
    ]

    html = render_template_string(

        HISTORY_TEMPLATE,

        applications=applications
    )

    return html_response(html)


# ==========================================
# LOCAL MODULE TEST
# ==========================================

if __name__ == "__main__":

    print("=" * 55)

    print("UP JANSAHAYAK APPLICATION TRACKING")

    print("=" * 55)

    applications = get_history()

    print(
        "TOTAL SAVED APPLICATIONS:",
        len(applications)
    )

    print("APPLICATION HISTORY: READY")

    print("APPLICATION TRACKING: READY")

    print("QR CODE GENERATION: AVAILABLE")

    print("DOWNLOADABLE RECEIPT: AVAILABLE")

    print("PRINT AND PDF OPTION: AVAILABLE")

    print("DEMO MODE: ENABLED")

    print("GOVERNMENT SUBMISSION: FALSE")

    print("EXTERNAL API CALLS: 0")

    print("=" * 55)