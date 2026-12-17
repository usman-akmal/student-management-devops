import json
import os
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, request

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get("STUDENT_DATABASE", "students.db")


def get_db():
    if "db" not in g:
        database = app.config["DATABASE"]
        if database != ":memory:":
            Path(database).parent.mkdir(parents=True, exist_ok=True)

        g.db = sqlite3.connect(database)
        g.db.row_factory = sqlite3.Row
        g.db.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                data TEXT NOT NULL
            )
            """
        )
        g.db.commit()
    return g.db


@app.teardown_appcontext
def close_db(_error):
    database = g.pop("db", None)
    if database is not None:
        database.close()


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


def student_from_row(row):
    student = json.loads(row["data"])
    student["id"] = row["id"]
    return student


def read_student_data():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "Request body must be a JSON object."}), 400)

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return None, (jsonify({"error": "A non-empty name is required."}), 400)

    student = dict(data)
    student.pop("id", None)
    student["name"] = name.strip()
    return student, None


@app.route("/students", methods=["GET"])
def get_students():
    search = request.args.get("search", "").strip()
    if search:
        rows = get_db().execute(
            "SELECT id, data FROM students WHERE instr(lower(name), lower(?)) > 0 ORDER BY id",
            (search,),
        ).fetchall()
    else:
        rows = get_db().execute(
            "SELECT id, data FROM students ORDER BY id"
        ).fetchall()
    return jsonify([student_from_row(row) for row in rows])


@app.route("/students", methods=["POST"])
def add_student():
    student, error = read_student_data()
    if error:
        return error

    cursor = get_db().execute(
        "INSERT INTO students (name, data) VALUES (?, ?)",
        (student["name"], json.dumps(student)),
    )
    get_db().commit()
    student["id"] = cursor.lastrowid
    return jsonify(
        {"message": "Student added successfully - V2", "student": student}
    ), 201


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    student, error = read_student_data()
    if error:
        return error

    result = get_db().execute(
        "UPDATE students SET name = ?, data = ? WHERE id = ?",
        (student["name"], json.dumps(student), student_id),
    )
    get_db().commit()
    if result.rowcount == 0:
        return jsonify({"error": "Student not found."}), 404

    student["id"] = student_id
    return jsonify({"message": "Student updated", "student": student})


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    database = get_db()
    row = database.execute(
        "SELECT id, data FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "Student not found."}), 404

    database.execute("DELETE FROM students WHERE id = ?", (student_id,))
    database.commit()
    return jsonify({"message": "Student deleted", "student": student_from_row(row)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
