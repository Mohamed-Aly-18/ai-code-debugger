from flask import Blueprint, jsonify, request

from models.schemas import DebugRequest
from services.debug_orchestrator import run_debug_session
from services.execution_engine import execute_code
from utils.parser import normalize_language, validate_code, validate_language


debug_bp = Blueprint("debug", __name__)

# In-memory session store (swap for a DB in production)
session_history: dict = {}


@debug_bp.route("/health")
def health():
    return jsonify({"status": "ok"})


@debug_bp.route("/debug", methods=["POST"])
def debug_code():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    code = data.get("code", "")
    error = data.get("error", "")
    language = data.get("language", "python")

    ok, msg = validate_code(code)
    if not ok:
        return jsonify({"error": msg}), 400

    ok, msg = validate_language(language)
    if not ok:
        return jsonify({"error": msg}), 400

    language = normalize_language(language)

    try:
        debug_request = DebugRequest(code=code, error=error, language=language)
        session = run_debug_session(debug_request)
        result = session.to_dict()
        session_history[session.session_id] = result
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@debug_bp.route("/execute", methods=["POST"])
def execute_snippet():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    code = data.get("code", "")
    language = data.get("language", "python")

    ok, msg = validate_code(code)
    if not ok:
        return jsonify({"error": msg}), 400

    ok, msg = validate_language(language)
    if not ok:
        return jsonify({"error": msg}), 400

    result = execute_code(code, normalize_language(language))
    return jsonify({
        "stdout": result.stdout,
        "stderr": result.stderr,
        "success": result.success,
        "returncode": result.returncode,
    }), 200


@debug_bp.route("/history", methods=["GET"])
def get_history():
    summaries = [
        {
            "session_id": s["session_id"],
            "language": s["language"],
            "success": s["success"],
            "total_iterations": s["total_iterations"],
            "timestamp": s["timestamp"],
            "original_error": s["original_error"][:100],
        }
        for s in session_history.values()
    ]
    summaries.sort(key=lambda x: x["timestamp"], reverse=True)
    return jsonify(summaries), 200


@debug_bp.route("/history/<session_id>", methods=["GET"])
def get_session(session_id: str):
    session = session_history.get(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    return jsonify(session), 200


@debug_bp.route("/history/<session_id>", methods=["DELETE"])
def delete_session(session_id: str):
    if session_id not in session_history:
        return jsonify({"error": "Session not found"}), 404
    del session_history[session_id]
    return jsonify({"message": "Session deleted"}), 200
