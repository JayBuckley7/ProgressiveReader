"""Grammar domain routes (LLM validation for example mining)."""
from __future__ import annotations

from ...utils.access_policy import require_user_ai_key

from flask import Blueprint, request, jsonify, current_app
from pydantic import ValidationError

from ...utils.clerk_auth import require_auth
from .controller import GrammarController

grammar_bp = Blueprint("grammar", __name__, url_prefix="/api/grammar")

def _get_json_dict() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Invalid JSON payload")
    return data

@grammar_bp.route("/validate-examples", methods=["POST"])
@require_auth
@require_user_ai_key
def validate_examples():
    try:
        data = _get_json_dict()
    except ValueError:
        return jsonify({"error": "Invalid request"}), 400

    try:
        container = current_app.extensions["container"]
        controller = GrammarController(
            openai_key_resolver=container.openai_key_resolver,
            make_grammar_service=container.make_grammar_service,
        )
        resp = controller.validate_examples(data)
        return jsonify(resp.model_dump())
    except ValueError:
        return jsonify({"error": "Invalid request"}), 400
    except Exception as e:
        current_app.logger.error("grammar request failed (%s)", type(e).__name__)
        return jsonify({"error": "Error during grammar validation"}), 500


@grammar_bp.route("/teach-examples", methods=["POST"])
@require_auth
@require_user_ai_key
def teach_examples():
    try:
        data = _get_json_dict()
    except ValueError:
        return jsonify({"error": "Invalid request"}), 400

    try:
        container = current_app.extensions["container"]
        controller = GrammarController(
            openai_key_resolver=container.openai_key_resolver,
            make_grammar_service=container.make_grammar_service,
        )
        resp = controller.teach_examples(data)
        return jsonify(resp.model_dump())
    except ValueError:
        return jsonify({"error": "Invalid request"}), 400
    except Exception as e:
        current_app.logger.error("grammar request failed (%s)", type(e).__name__)
        return jsonify({"error": "Error during grammar teaching generation"}), 500
