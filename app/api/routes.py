from flask import jsonify, g
from app.api import api_bp
from app.auth.decorators import token_required, role_required


@api_bp.route("/profile")
@token_required
def profile():
    return jsonify({
        "user_id": g.current_user["sub"],
        "username": g.current_user["username"],
        "role": g.current_user["role"],
    })


@api_bp.route("/admin/dashboard")
@token_required
@role_required("admin")
def admin_dashboard():
    return jsonify({"message": "Admin dashboard", "admin": g.current_user["username"]})
