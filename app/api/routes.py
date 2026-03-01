from flask import jsonify, g, request
from app import db
from app.models import User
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


@api_bp.route("/admin/users")
@token_required
@role_required("admin")
def list_users():
    users = User.query.all()
    return jsonify({"users": [u.to_dict() for u in users]})


@api_bp.route("/admin/users/<int:user_id>")
@token_required
@role_required("admin")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": user.to_dict()})


@api_bp.route("/admin/users/<int:user_id>/role", methods=["PUT"])
@token_required
@role_required("admin")
def update_user_role(user_id):
    data = request.get_json()
    if not data or "role" not in data:
        return jsonify({"error": "Role is required"}), 400

    new_role = data["role"]
    if new_role not in ("user", "admin"):
        return jsonify({"error": "Role must be 'user' or 'admin'"}), 400

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    user.role = new_role
    db.session.commit()

    return jsonify({"message": "Role updated", "user": user.to_dict()})
