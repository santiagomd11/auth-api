from flask import jsonify, g
from app.api import api_bp
from app.auth.decorators import token_required


@api_bp.route("/profile")
@token_required
def profile():
    return jsonify({
        "user_id": g.current_user["sub"],
        "username": g.current_user["username"],
        "role": g.current_user["role"],
    })
