
from models.task import Task
from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3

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
            completed INTEGER DEFAULT 0
        )
    """)

    # Memeriksa apakah kolom completed sudah ada
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
    ]

    if "completed" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN completed INTEGER DEFAULT 0
        """)

    conn.commit()
    conn.close()


# Halaman utama
@app.route("/")
def home():
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()

    return render_template("index.html", tasks=tasks)

# Menambahkan tugas
@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()

    if title:
        task = Task(title)

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO tasks (title) VALUES (?)",
            (task.title,)
        )
        conn.commit()
        conn.close()

    return redirect(url_for("home"))



# Mengedit tugas

# Mengedit tugas
@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    conn = get_db_connection()

    # Mencari tugas berdasarkan ID
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    # Jika tugas tidak ditemukan
    if task is None:
        conn.close()
        return "Tugas tidak ditemukan", 404

    # Jika formulir dikirim
    if request.method == "POST":
        title = request.form.get("title", "").strip()

        if not title:
            conn.close()
            return "Judul tugas tidak boleh kosong", 400

        try:
            task_object = Task(title)

            conn.execute(
                "UPDATE tasks SET title = ? WHERE id = ?",
                (task_object.title, task_id)
            )

            conn.commit()

        except ValueError as error:
            conn.close()
            return str(error), 400

        conn.close()
        return redirect(url_for("home"))

    # Menampilkan halaman edit
    conn.close()
    return render_template("edit.html", task=task)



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
    app.run(debug=True)
