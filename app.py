from flask import Flask, render_template, request, redirect, session
from functools import wraps
from datetime import datetime
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "college.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")

ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_HASH = generate_password_hash(os.environ.get("ADMIN_PASSWORD", "admin123"))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            duration TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            details TEXT,
            date TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            roll_no TEXT,
            course TEXT
        )
    """)
    count = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    if count == 0:
        starter = [
            ("BCA", "3 Years"),
            ("BBA", "3 Years"),
            ("B.Com", "3 Years"),
            ("B.Sc", "3 Years"),
            ("MCA", "2 Years"),
            ("MBA", "2 Years"),
        ]
        conn.executemany(
            "INSERT INTO courses (name, duration) VALUES (?, ?)", starter
        )
    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    conn = get_db()
    latest = conn.execute(
        "SELECT * FROM notices ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return render_template("index.html", notices=latest)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/courses")
def courses():
    conn = get_db()
    course_list = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()
    return render_template("courses.html", courses=course_list)


@app.route("/notices")
def notices():
    conn = get_db()
    all_notices = conn.execute("SELECT * FROM notices ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("notices.html", notices=all_notices)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    sent = False
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
            (request.form["name"], request.form["email"], request.form["message"]),
        )
        conn.commit()
        conn.close()
        sent = True
    return render_template("contact.html", sent=sent)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        user_ok = request.form["username"] == ADMIN_USER
        pass_ok = check_password_hash(ADMIN_HASH, request.form["password"])
        if user_ok and pass_ok:
            session["admin"] = True
            return redirect("/admin")
        error = "Wrong username or password"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/admin")
@login_required
def admin():
    conn = get_db()
    course_list = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()
    return render_template("admin.html", courses=course_list)


@app.route("/admin/add", methods=["POST"])
@login_required
def add_course():
    conn = get_db()
    conn.execute(
        "INSERT INTO courses (name, duration) VALUES (?, ?)",
        (request.form["name"], request.form["duration"]),
    )
    conn.commit()
    conn.close()
    return redirect("/admin")


@app.route("/admin/delete/<int:course_id>", methods=["POST"])
@login_required
def delete_course(course_id):
    conn = get_db()
    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    return redirect("/admin")


@app.route("/admin/notices", methods=["GET", "POST"])
@login_required
def admin_notices():
    conn = get_db()
    if request.method == "POST":
        today = datetime.now().strftime("%d-%m-%Y")
        conn.execute(
            "INSERT INTO notices (title, details, date) VALUES (?, ?, ?)",
            (request.form["title"], request.form["details"], today),
        )
        conn.commit()
    all_notices = conn.execute("SELECT * FROM notices ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin_notices.html", notices=all_notices)


@app.route("/admin/notices/delete/<int:notice_id>", methods=["POST"])
@login_required
def delete_notice(notice_id):
    conn = get_db()
    conn.execute("DELETE FROM notices WHERE id = ?", (notice_id,))
    conn.commit()
    conn.close()
    return redirect("/admin/notices")


@app.route("/admin/students", methods=["GET", "POST"])
@login_required
def admin_students():
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "INSERT INTO students (name, roll_no, course) VALUES (?, ?, ?)",
            (request.form["name"], request.form["roll_no"], request.form["course"]),
        )
        conn.commit()
    all_students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    course_list = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()
    return render_template(
        "admin_students.html", students=all_students, courses=course_list
    )


@app.route("/admin/students/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect("/admin/students")


@app.route("/messages")
@login_required
def messages():
    conn = get_db()
    all_messages = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("messages.html", messages=all_messages)


@app.route("/search", methods=["GET", "POST"])
def search():
    results = None
    query = ""
    if request.method == "POST":
        query = request.form["query"].strip()
        conn = get_db()
        results = conn.execute(
            "SELECT * FROM students WHERE roll_no = ? OR name LIKE ?",
            (query, "%" + query + "%"),
        ).fetchall()
        conn.close()
    return render_template("search.html", results=results, query=query)

init_db()

if __name__ == "__main__":
    app.run(debug=True)