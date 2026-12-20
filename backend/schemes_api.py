from flask import Blueprint, jsonify
from database import get_all_schemes

schemes_api = Blueprint("schemes_api", __name__)


@schemes_api.route("/api/schemes", methods=["GET"])
def list_schemes():

    try:
        schemes = get_all_schemes()

        return jsonify({
            "status": "success",
            "total": len(schemes),
            "schemes": schemes
        })

    except Exception as error:

        print("Scheme API Error:", error)

        return jsonify({
            "status": "error",
            "error": "Unable to load schemes"
        }), 500