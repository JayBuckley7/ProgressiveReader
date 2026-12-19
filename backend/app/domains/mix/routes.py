"""Mix mode routes (LLM-assisted ambiguous swap refinement)."""
from __future__ import annotations

from ...utils.access_policy import require_user_ai_key

from flask import Blueprint, jsonify, request, current_app
from pydantic import ValidationError

from ...utils.clerk_auth import require_auth
from .controller import MixController

mix_bp = Blueprint("mix", __name__, url_prefix="/api/mix")


@mix_bp.route("/refine", methods=["POST"])
@require_auth
@require_user_ai_key
def refine_swaps():
    try:
        data = request.get_json() or {}
    except ValidationError:
        return jsonify({"error": "Invalid request"}), 400
    except Exception:
        return jsonify({"error": "Invalid request"}), 400

    container = current_app.extensions["container"]

    try:
        controller = MixController(
            openai_key_resolver=container.openai_key_resolver,
            make_mix_service=container.make_mix_service,
        )
        result = controller.refine_swaps(data)
        return jsonify(result.model_dump())
    except ValueError:
        return jsonify({"error": "Invalid request"}), 400
    except Exception as e:
        current_app.logger.error("mix request failed (%s)", type(e).__name__)
        return jsonify({"error": "Error during refine"}), 500


__all__ = ["mix_bp"]
