from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_NAME = "database.db"


# ---------- DATABASE SETUP ----------
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------- HOME / READ ----------
@app.route("/")
def index():
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users").fetchall()
    conn.close()

    users_list = [dict(user) for user in users]
    return jsonify({"users": users_list})


# ---------- CREATE ----------
@app.route("/add", methods=["POST"])
def add():
    data = request.get_json()
    name = data.get("name")

    if not name:
        return jsonify({"error": "Name is required"}), 400

    conn = get_db_connection()
    cursor = conn.execute("INSERT INTO users (name) VALUES (?)", (name,))
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({"id": user_id, "name": name}), 201


# ---------- UPDATE ----------
@app.route("/edit/<int:id>", methods=["PUT"])
def edit(id):
    data = request.get_json()
    name = data.get("name")

    if not name:
        return jsonify({"error": "Name is required"}), 400

    conn = get_db_connection()
    conn.execute("UPDATE users SET name=? WHERE id=?", (name, id))
    conn.commit()
    conn.close()

    return jsonify({"id": id, "name": name})


# ---------- DELETE ----------
@app.route("/delete/<int:id>", methods=["DELETE"])
def delete(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM users WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "User deleted"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
