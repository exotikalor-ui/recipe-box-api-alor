import datetime
import os
import sqlite3

import jwt
from dotenv import load_dotenv
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

auth_bp = Blueprint("auth", __name__)
DATABASE = "recipes.db"
JWT_SECRET = os.getenv("JWT_SECRET")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password")

    if not username or not email or not isinstance(password, str) or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (username, email, password_hash),
        )
        conn.commit()
        user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({"error": "username or email already exists"}), 409
    finally:
        conn.close()

    return jsonify(
        {
            "id": user_id,
            "username": username,
            "email": email,
        }
    ), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    identifier = (data.get("username") or data.get("email") or "").strip().lower()
    password = data.get("password")

    if not identifier or not isinstance(password, str) or not password:
        return jsonify({"error": "username or email and password are required"}), 400

    conn = get_db_connection()
    try:
        user = conn.execute(
            """
            SELECT id, username, email, password_hash
            FROM users
            WHERE LOWER(username) = ? OR LOWER(email) = ?
            """,
            (identifier, identifier),
        ).fetchone()
    finally:
        conn.close()

    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "invalid credentials"}), 401

    if not JWT_SECRET:
        return jsonify({"error": "server configuration error"}), 500

    payload = {
        "sub": str(user["id"]),
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    return jsonify(
        {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "token": token,
        }
    ), 200
