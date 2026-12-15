import json
import os
from pathlib import Path

from flask import Flask, jsonify, make_response, send_from_directory

app = Flask(__name__)

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "serverdata.json"
ASSETS_DIR = ROOT / "assets"

DEFAULT_DATA = {
    "min-console-version": "1.0.1",
    "admins": [],
    "super-admins": []
}


def load_server_data():
    """
    Load server data from CONSOLE_SERVER_DATA_JSON when configured,
    otherwise use data/serverdata.json.

    Vercel deployments are read-only/ephemeral at runtime, so edit the
    committed JSON file and redeploy, or set the environment variable.
    """
    raw = os.environ.get("CONSOLE_SERVER_DATA_JSON")
    try:
        data = json.loads(raw) if raw else json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, TypeError):
        app.logger.exception("Could not load console server data")
        data = DEFAULT_DATA.copy()

    # Keep the exact keys and value types expected by ServerData.cs.
    if not isinstance(data, dict):
        data = DEFAULT_DATA.copy()

    version = data.get("min-console-version", DEFAULT_DATA["min-console-version"])
    admins = data.get("admins", [])
    super_admins = data.get("super-admins", [])

    if not isinstance(version, str):
        version = DEFAULT_DATA["min-console-version"]
    if not isinstance(admins, list):
        admins = []
    if not isinstance(super_admins, list):
        super_admins = []

    clean_admins = []
    for item in admins:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        user_id = item.get("user-id")
        if isinstance(name, str) and isinstance(user_id, str) and name and user_id:
            clean_admins.append({"name": name, "user-id": user_id})

    clean_super_admins = [
        value for value in super_admins if isinstance(value, str) and value
    ]

    return {
        "min-console-version": version,
        "admins": clean_admins,
        "super-admins": clean_super_admins
    }


@app.get("/serverdata")
def serverdata():
    response = make_response(jsonify(load_server_data()))
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/version")
def version():
    data = load_server_data()
    return jsonify({
        "min-console-version": data["min-console-version"]
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "console-backend"})


@app.get("/assets/<path:filename>")
def assets(filename):
    # Only serve files placed inside the assets directory.
    if filename not in {"icon.png", "crown.png"}:
        return jsonify({"error": "asset_not_found"}), 404
    return send_from_directory(ASSETS_DIR, filename)


@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "not_found"}), 404


@app.errorhandler(500)
def server_error(_error):
    app.logger.exception("Unhandled server error")
    return jsonify({"error": "internal_server_error"}), 500
