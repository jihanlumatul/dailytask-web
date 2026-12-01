
from models.task import Task
from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Menghubungkan aplikasi dengan database
def get_db_connection():
    conn = sqlite3.connect("dailytask.db")
    conn.row_factory = sqlite3.Row
    return conn

# Membuat tabel jika belum tersedia
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            deadline DATETIME
        )
    """)

    # Memeriksa kolom yang sudah ada
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
    ]

    # Menambahkan kolom completed jika belum ada
    if "completed" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN completed INTEGER DEFAULT 0
        """)

    # Menambahkan kolom deadline jika belum ada
    if "deadline" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN deadline DATETIME
        """)

    conn.commit()
    conn.close()




# Halaman utama

@app.route("/")
def home():
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()

    now = datetime.now().strftime("%Y-%m-%dT%H:%M")

    total_deadline = sum(
        1 for task in tasks if task["deadline"]
    )

    overdue_tasks = sum(
        1 for task in tasks
        if task["deadline"]
        and task["deadline"] < now
        and task["completed"] == 0
    )

    return render_template(
        "index.html",
        tasks=tasks,
        now=now,
        total_deadline=total_deadline,
        overdue_tasks=overdue_tasks
    )



# Menambahkan tugas

@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    deadline = request.form.get("deadline", "").strip()

    # Validasi judul tugas
    if not title:
        return "Judul tugas tidak boleh kosong", 400

    conn = None

    try:
        task = Task(title)

        conn = get_db_connection()

        conn.execute(
            "INSERT INTO tasks (title, deadline) VALUES (?, ?)",
            (task.title, deadline if deadline else None)
        )

        conn.commit()

    except sqlite3.Error:
        if conn:
            conn.rollback()

        return "Terjadi kesalahan saat menyimpan tugas", 500

    finally:
        if conn:
            conn.close()

    return redirect(url_for("home"))





# Mengedit tugas

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    conn = None

    try:
        conn = get_db_connection()

        task = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if task is None:
            return "Tugas tidak ditemukan", 404

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            deadline = request.form.get("deadline", "").strip()

            if not title:
                return "Judul tugas tidak boleh kosong", 400

            task_object = Task(title)

            conn.execute(
                """
                UPDATE tasks
                SET title = ?, deadline = ?
                WHERE id = ?
                """,
                (task_object.title, deadline if deadline else None, task_id)
            )

            conn.commit()
            return redirect(url_for("home"))

        return render_template("edit.html", task=task)

    except sqlite3.Error:
        if conn:
            conn.rollback()

        return "Terjadi kesalahan saat mengedit tugas", 500

    except ValueError as error:
        return str(error), 400

    finally:
        if conn:
            conn.close()



# Menghapus tugas
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Mengubah status tugas

@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    conn = get_db_connection()

    data = conn.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    if data is None:
        conn.close()
        return "Tugas tidak ditemukan", 404

    task = Task(data["title"], data["completed"])
    task.toggle_status()

    conn.execute(
        "UPDATE tasks SET completed = ? WHERE id = ?",
        (int(task.completed), task_id)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))



# ==================================
# REST API DAILYTASK
# ==================================

# 1. Mengambil semua tugas (GET)
@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    try:
        conn = get_db_connection()

        tasks = conn.execute(
            "SELECT * FROM tasks"
        ).fetchall()

        result = [dict(task) for task in tasks]

        conn.close()

        return jsonify({
            "success": True,
            "data": result
        }), 200

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "message": "Gagal mengambil data tugas"
        }), 500


# 2. Menambahkan tugas (POST)
@app.route("/api/tasks", methods=["POST"])
def api_add_task():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Data JSON tidak valid"
        }), 400

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "success": False,
            "message": "Judul tugas wajib diisi"
        }), 400

    try:
        task = Task(title.strip())

        conn = get_db_connection()

        cursor = conn.execute(
            "INSERT INTO tasks (title) VALUES (?)",
            (task.title,)
        )

        conn.commit()
        task_id = cursor.lastrowid
        conn.close()

        return jsonify({
            "success": True,
            "message": "Tugas berhasil ditambahkan",
            "id": task_id
        }), 201

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "message": "Gagal menyimpan tugas"
        }), 500


# 3. Mengubah tugas (PUT)
@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def api_update_task(task_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Data JSON tidak valid"
        }), 400

    title = data.get("title")
    completed = data.get("completed", 0)

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "success": False,
            "message": "Judul tugas wajib diisi"
        }), 400

    if not isinstance(completed, (bool, int)) or completed not in (0, 1):
        return jsonify({
            "success": False,
            "message": "Status tugas harus 0 atau 1"
        }), 400

    try:
        task = Task(title.strip(), completed)

        conn = get_db_connection()

        cursor = conn.execute(
            """
            UPDATE tasks
            SET title = ?, completed = ?
            WHERE id = ?
            """,
            (task.title, int(task.completed), task_id)
        )

        conn.commit()

        if cursor.rowcount == 0:
            conn.close()
            return jsonify({
                "success": False,
                "message": "Tugas tidak ditemukan"
            }), 404

        conn.close()

        return jsonify({
            "success": True,
            "message": "Tugas berhasil diperbarui"
        }), 200

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "message": "Gagal memperbarui tugas"
        }), 500


# 4. Menghapus tugas (DELETE)
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    try:
        conn = get_db_connection()

        cursor = conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        conn.commit()

        if cursor.rowcount == 0:
            conn.close()
            return jsonify({
                "success": False,
                "message": "Tugas tidak ditemukan"
            }), 404

        conn.close()

        return jsonify({
            "success": True,
            "message": "Tugas berhasil dihapus"
        }), 200

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "message": "Gagal menghapus tugas"
        }), 500


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)