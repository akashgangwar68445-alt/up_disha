import sys
import traceback
from pathlib import Path
from flask import Flask, jsonify

BACKEND_DIR = str(Path(__file__).resolve().parent)

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

try:
    from app import app
except Exception:
    error_details = traceback.format_exc()
    app = Flask(__name__)

    @app.route("/api/health", methods=["GET"])
    def diagnostic_health():
        return jsonify({
            "status": "STARTUP_FAILED",
            "error": error_details
        }), 500
