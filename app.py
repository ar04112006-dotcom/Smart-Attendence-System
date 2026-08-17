import os
import sqlite3
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "attendance.db")

app = Flask(__name__)
app.secret_key = "change-this-secret-key"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        class_name TEXT NOT NULL,
        email TEXT,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        attendance_date TEXT NOT NULL,
        attendance_time TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Present',
        UNIQUE(student_id, attendance_date),
        FOREIGN KEY(student_id) REFERENCES students(id)
    );
    """)
    conn.commit()
    conn.close()


@app.context_processor
def inject_globals():
    return {"today": date.today().strftime("%Y-%m-%d")}


@app.route("/")
def dashboard():
    conn = get_db()
    students = conn.execute("SELECT * FROM students ORDER BY roll_no").fetchall()
    present = conn.execute(
        "SELECT COUNT(*) c FROM attendance WHERE attendance_date=? AND status='Present'",
        (date.today().isoformat(),)
    ).fetchone()["c"]
    total = len(students)
    absent = max(total - present, 0)
    percentage = round((present / total) * 100, 2) if total else 0

    recent = conn.execute("""
        SELECT a.*, s.roll_no, s.name, s.class_name
        FROM attendance a
        JOIN students s ON s.id=a.student_id
        ORDER BY a.id DESC LIMIT 10
    """).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        students=students, total=total, present=present,
        absent=absent, percentage=percentage, recent=recent
    )


@app.route("/students")
def students():
    conn = get_db()
    rows = conn.execute("SELECT * FROM students ORDER BY roll_no").fetchall()
    conn.close()
    return render_template("students.html", students=rows)


@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        roll_no = request.form.get("roll_no", "").strip()
        name = request.form.get("name", "").strip()
        class_name = request.form.get("class_name", "").strip()
        email = request.form.get("email", "").strip()

        if not roll_no or not name or not class_name:
            flash("Roll number, name and class are required.", "danger")
            return redirect(url_for("add_student"))

        conn = get_db()
        try:
            conn.execute(
                """INSERT INTO students
                   (roll_no, name, class_name, email, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (roll_no, name, class_name, email, datetime.now().isoformat(timespec="seconds"))
            )
            conn.commit()
            flash("Student added successfully.", "success")
        except sqlite3.IntegrityError:
            flash("That roll number already exists.", "danger")
        finally:
            conn.close()

        return redirect(url_for("students"))

    return render_template("add_student.html")


@app.post("/students/delete/<int:student_id>")
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
    conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()
    flash("Student deleted.", "success")
    return redirect(url_for("students"))


@app.route("/attendance")
def attendance():
    selected_date = request.args.get("date", date.today().isoformat())
    conn = get_db()
    rows = conn.execute("""
        SELECT s.id, s.roll_no, s.name, s.class_name,
               a.attendance_time, COALESCE(a.status, 'Absent') AS status
        FROM students s
        LEFT JOIN attendance a
          ON a.student_id=s.id AND a.attendance_date=?
        ORDER BY s.roll_no
    """, (selected_date,)).fetchall()
    conn.close()
    return render_template("attendance.html", rows=rows, selected_date=selected_date)


@app.post("/attendance/mark/<int:student_id>")
def mark_attendance(student_id):
    now = datetime.now()
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()

    if not student:
        conn.close()
        flash("Student not found.", "danger")
        return redirect(url_for("attendance"))

    conn.execute("""
        INSERT INTO attendance(student_id, attendance_date, attendance_time, status)
        VALUES (?, ?, ?, 'Present')
        ON CONFLICT(student_id, attendance_date)
        DO UPDATE SET attendance_time=excluded.attendance_time, status='Present'
    """, (student_id, now.date().isoformat(), now.strftime("%H:%M:%S")))
    conn.commit()
    conn.close()
    flash(f"Attendance marked for {student['name']}.", "success")
    return redirect(url_for("attendance"))


@app.route("/reports")
def reports():
    conn = get_db()
    rows = conn.execute("""
        SELECT s.id, s.roll_no, s.name, s.class_name,
               COUNT(CASE WHEN a.status='Present' THEN 1 END) AS present_days,
               COUNT(a.id) AS recorded_days
        FROM students s
        LEFT JOIN attendance a ON a.student_id=s.id
        GROUP BY s.id
        ORDER BY s.roll_no
    """).fetchall()
    conn.close()
    return render_template("reports.html", rows=rows)


@app.route("/api/students")
def api_students():
    conn = get_db()
    rows = conn.execute("SELECT id, roll_no, name, class_name FROM students ORDER BY roll_no").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
