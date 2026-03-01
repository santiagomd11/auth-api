import logging
import re
from flask import request, jsonify
from app import db
from app.models import User
from app.auth import auth_bp
from app.auth.tokens import generate_access_token, generate_refresh_token

log = logging.getLogger(__name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    errors = []
    if not username or len(username) < 3:
        errors.append("Username must be at least 3 characters")
    if not email or not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        errors.append("A valid email is required")
    if not password or len(password) < 8:
        errors.append("Password must be at least 8 characters")

    if errors:
        return jsonify({"error": errors}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already taken"}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User created", "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    username = data.get("username", "")
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    if not user.is_active:
        return jsonify({"error": "Account is deactivated"}), 403

    log.info("User %s logged in", username)

    return jsonify({
        "access_token": generate_access_token(user),
        "refresh_token": generate_refresh_token(user),
        "user": user.to_dict(),
    }), 200
