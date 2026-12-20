from pathlib import Path
from flask import send_from_directory, abort
from app import app
from voice_agent import sock

sock.init_app(app)
root = Path(__file__).resolve().parent.parent

folders = [
    p.parent for p in root.rglob("index.html")
    if all(
        (p.parent / name).is_file()
        for name in [
            "script.js",
            "style.css",
            "recommendations.js",
            "applications.js",
            "schemes.js",
            "tracking.js"
        ]
    )
]

if len(folders) != 1:
    raise SystemExit(
        f"Frontend folder matches: {folders}"
    )

frontend = folders[0].resolve()

print("FRONTEND FOUND:", frontend)

ALLOWED_FILES = {
    "index.html",
    "style.css",
    "script.js",
    "recommendations.js",
    "applications.js",
    "schemes.js",
    "tracking.js",
    "voice_assistant.js",
    "live_voice.html",
}


@app.route("/portal/")
@app.route("/portal/<path:filename>")
def serve_portal(filename="index.html"):

    if filename not in ALLOWED_FILES:
        abort(404)

    response = send_from_directory(
        frontend, filename
    )

    response.headers["Cache-Control"] = "no-store"

    return response


with app.test_client() as client:

    for filename in ALLOWED_FILES:

        response = client.get(
            "/portal/" + filename
        )

        assert response.status_code == 200, filename

        print("FILE OK:", filename)

    response = client.post(
        "/api/chat",
        json={
            "message": "What is PM Vidyalaxmi Scheme?",
            "language": "en"
        }
    )

    data = response.get_json()

    assert response.status_code == 200, data

    assert data.get("source") in (
        "rag_only", "ai_rag"
    ), data

    assert "vidyalaxmi" in str(
        data.get("sources", [])
    ).lower(), data

    print("CHATBOT TEST PASSED")
    print("ANSWER:", data.get("reply"))


print("=" * 50)
print("ALL PORTAL TESTS PASSED")
print("OPEN: http://127.0.0.1:5000/portal/index.html")
print("=" * 50)

app.run(
    host="127.0.0.1",
    port=5001,
    debug=False,
    threaded=True,
    use_reloader=False
)
