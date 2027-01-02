import json
import os
import re
import secrets
import sqlite3
import time
from functools import wraps

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db, init_app, init_db
from question_bank import generate_questions


DEFAULT_SUBJECTS = ("Mathematics", "Science", "Computer Science", "History")


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("EXAM_GENIUS_SECRET") or secrets.token_hex(32),
        DATABASE=os.environ.get("EXAM_GENIUS_DATABASE", os.path.join(app.root_path, "exam_genius.db")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)
    init_app(app)
    init_db(app)

    @app.before_request
    def protect_posts():
        if request.method == "POST":
            submitted = request.form.get("csrf_token", "")
            expected = session.get("_csrf_token", "")
            if not expected or not secrets.compare_digest(submitted, expected):
                abort(400, description="The form expired. Please reload the page and try again.")

    @app.context_processor
    def inject_template_values():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return {"csrf_token": session["_csrf_token"], "current_user": g.get("user")}

    @app.before_request
    def load_user():
        user_id = session.get("user_id")
        g.user = get_db().execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone() if user_id else None

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("login", next=request.path))
            return view(*args, **kwargs)
        return wrapped

    def owned_subject(subject_id):
        row = get_db().execute(
            "SELECT * FROM subjects WHERE id = ? AND user_id = ?", (subject_id, g.user["id"])
        ).fetchone()
        if row is None:
            abort(404)
        return row

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/register", methods=("GET", "POST"))
    def register():
        if g.user:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            errors = []
            if len(name) < 2 or len(name) > 80:
                errors.append("Enter a name between 2 and 80 characters.")
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                errors.append("Enter a valid email address.")
            if len(password) < 8:
                errors.append("Password must be at least 8 characters.")
            if password != confirm:
                errors.append("Passwords do not match.")
            db = get_db()
            if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
                errors.append("An account with that email already exists.")
            if errors:
                for error in errors:
                    flash(error, "danger")
            else:
                cursor = db.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
                user_id = cursor.lastrowid
                db.executemany(
                    "INSERT INTO subjects (user_id, name, description) VALUES (?, ?, ?)",
                    [(user_id, subject, "A starter subject for your study plan.") for subject in DEFAULT_SUBJECTS],
                )
                db.commit()
                session.clear()
                session["user_id"] = user_id
                flash("Your account is ready. Welcome to Exam Genius!", "success")
                return redirect(url_for("dashboard"))
        return render_template("register.html")

    @app.route("/login", methods=("GET", "POST"))
    def login():
        if g.user:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            identity = request.form.get("identity", "").strip()
            password = request.form.get("password", "")
            user = get_db().execute(
                "SELECT * FROM users WHERE email = ? COLLATE NOCASE OR name = ? COLLATE NOCASE",
                (identity, identity),
            ).fetchone()
            if user is None or not check_password_hash(user["password_hash"], password):
                flash("The email/name or password is incorrect.", "danger")
            else:
                session.clear()
                session["user_id"] = user["id"]
                flash("Welcome back!", "success")
                destination = request.args.get("next", "")
                return redirect(destination if destination.startswith("/") and not destination.startswith("//") else url_for("dashboard"))
        return render_template("login.html")

    @app.route("/forgot-password", methods=("GET", "POST"))
    def forgot_password():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            user = get_db().execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
            if user:
                session["password_reset_user"] = user["id"]
                session["password_reset_at"] = int(time.time())
                flash("Account verified. Set a new password below.", "success")
                return redirect(url_for("reset_password"))
            flash("If that email belongs to an account, you can continue with password reset.", "info")
        return render_template("forgot_password.html")

    @app.route("/reset-password", methods=("GET", "POST"))
    def reset_password():
        user_id = session.get("password_reset_user")
        issued_at = session.get("password_reset_at", 0)
        if not user_id or time.time() - issued_at > 600:
            session.pop("password_reset_user", None)
            session.pop("password_reset_at", None)
            flash("Your reset session expired. Please start again.", "warning")
            return redirect(url_for("forgot_password"))
        if request.method == "POST":
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            if len(password) < 8:
                flash("Password must be at least 8 characters.", "danger")
            elif password != confirm:
                flash("Passwords do not match.", "danger")
            else:
                get_db().execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(password), user_id))
                get_db().commit()
                session.pop("password_reset_user", None)
                session.pop("password_reset_at", None)
                flash("Password updated. Please log in.", "success")
                return redirect(url_for("login"))
        return render_template("reset_password.html")

    @app.route("/logout", methods=("GET", "POST"))
    @login_required
    def logout():
        if request.method == "GET":
            return render_template("logout.html", confirm=True)
        session.clear()
        return render_template("logout.html", confirm=False)

    @app.route("/dashboard")
    @login_required
    def dashboard():
        db = get_db()
        subject_count = db.execute("SELECT COUNT(*) FROM subjects WHERE user_id = ?", (g.user["id"],)).fetchone()[0]
        question_count = db.execute("SELECT COUNT(*) FROM questions WHERE user_id = ?", (g.user["id"],)).fetchone()[0]
        exam_count = db.execute("SELECT COUNT(*) FROM exam_results WHERE user_id = ?", (g.user["id"],)).fetchone()[0]
        activities = db.execute(
            """SELECT 'Exam completed' AS label, er.created_at AS created_at, s.name AS detail
               FROM exam_results er JOIN subjects s ON s.id = er.subject_id WHERE er.user_id = ?
               UNION ALL
               SELECT 'Question set generated', gh.created_at, s.name || ' · ' || gh.topic
               FROM generated_history gh JOIN subjects s ON s.id = gh.subject_id WHERE gh.user_id = ?
               ORDER BY created_at DESC LIMIT 5""",
            (g.user["id"], g.user["id"]),
        ).fetchall()
        return render_template(
            "dashboard.html", subject_count=subject_count, question_count=question_count,
            exam_count=exam_count, activities=activities,
        )

    @app.route("/generator", methods=("GET", "POST"))
    @login_required
    def question_generator():
        subjects = get_db().execute("SELECT * FROM subjects WHERE user_id = ? ORDER BY name", (g.user["id"],)).fetchall()
        if request.method == "POST":
            subject_id = request.form.get("subject_id", type=int)
            subject = owned_subject(subject_id) if subject_id else None
            topic = request.form.get("topic", "").strip()
            difficulty = request.form.get("difficulty", "")
            count = request.form.get("count", type=int)
            if not subject or not topic or len(topic) > 100 or difficulty not in {"Easy", "Medium", "Hard"} or count not in range(1, 11):
                flash("Choose a subject, enter a topic, and select valid generation settings.", "danger")
            else:
                questions = generate_questions(subject["name"], topic, difficulty, count)
                db = get_db()
                ids = []
                for question in questions:
                    cursor = db.execute(
                        """INSERT INTO questions
                           (user_id, subject_id, topic, difficulty, prompt, options_json, answer_index, explanation)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (g.user["id"], subject_id, topic, difficulty, question["prompt"],
                         json.dumps(question["options"]), question["answer_index"], question["explanation"]),
                    )
                    ids.append(cursor.lastrowid)
                cursor = db.execute(
                    """INSERT INTO generated_history
                       (user_id, subject_id, topic, difficulty, question_ids_json) VALUES (?, ?, ?, ?, ?)""",
                    (g.user["id"], subject_id, topic, difficulty, json.dumps(ids)),
                )
                db.commit()
                return redirect(url_for("generated_questions", history_id=cursor.lastrowid))
        return render_template("generator.html", subjects=subjects)

    @app.route("/generated/<int:history_id>")
    @login_required
    def generated_questions(history_id):
        db = get_db()
        history = db.execute(
            """SELECT gh.*, s.name AS subject_name FROM generated_history gh
               JOIN subjects s ON s.id = gh.subject_id WHERE gh.id = ? AND gh.user_id = ?""",
            (history_id, g.user["id"]),
        ).fetchone()
        if history is None:
            abort(404)
        ids = json.loads(history["question_ids_json"])
        questions = []
        if ids:
            marks = ",".join("?" for _ in ids)
            rows = db.execute(
                f"SELECT * FROM questions WHERE user_id = ? AND id IN ({marks}) ORDER BY id",
                [g.user["id"], *ids],
            ).fetchall()
            questions = [dict(row, options=json.loads(row["options_json"])) for row in rows]
        return render_template("generated_questions.html", history=history, questions=questions)

    @app.route("/study-materials", methods=("GET", "POST"))
    @login_required
    def study_materials():
        db = get_db()
        if request.method == "POST":
            action = request.form.get("action")
            if action == "add_subject":
                name = request.form.get("name", "").strip()
                description = request.form.get("description", "").strip()
                if not name or len(name) > 80:
                    flash("Subject name is required and must be 80 characters or fewer.", "danger")
                else:
                    try:
                        db.execute("INSERT INTO subjects (user_id, name, description) VALUES (?, ?, ?)", (g.user["id"], name, description[:300]))
                        db.commit()
                        flash("Subject added.", "success")
                    except sqlite3.IntegrityError:
                        flash("You already have a subject with that name.", "danger")
            elif action == "edit_subject":
                subject = owned_subject(request.form.get("subject_id", type=int))
                name = request.form.get("name", "").strip()
                description = request.form.get("description", "").strip()
                if not name or len(name) > 80:
                    flash("Enter a valid subject name.", "danger")
                else:
                    try:
                        db.execute("UPDATE subjects SET name = ?, description = ? WHERE id = ?", (name, description[:300], subject["id"]))
                        db.commit()
                        flash("Subject updated.", "success")
                    except sqlite3.IntegrityError:
                        flash("You already have a subject with that name.", "danger")
            elif action == "delete_subject":
                subject = owned_subject(request.form.get("subject_id", type=int))
                db.execute("DELETE FROM subjects WHERE id = ?", (subject["id"],))
                db.commit()
                flash("Subject and its study materials were deleted.", "success")
            elif action == "add_topic":
                subject = owned_subject(request.form.get("subject_id", type=int))
                topic = request.form.get("topic", "").strip()
                if not topic or len(topic) > 100:
                    flash("Enter a topic name of 100 characters or fewer.", "danger")
                else:
                    try:
                        db.execute("INSERT INTO topics (subject_id, name) VALUES (?, ?)", (subject["id"], topic))
                        db.commit()
                        flash("Topic added.", "success")
                    except Exception as exc:
                        if "UNIQUE" not in str(exc):
                            raise
                        flash("That topic already exists in this subject.", "danger")
            elif action == "add_material":
                topic_id = request.form.get("topic_id", type=int)
                topic_row = db.execute(
                    """SELECT t.id FROM topics t JOIN subjects s ON s.id = t.subject_id
                       WHERE t.id = ? AND s.user_id = ?""", (topic_id, g.user["id"])
                ).fetchone()
                title = request.form.get("title", "").strip()
                notes = request.form.get("notes", "").strip()
                if not topic_row:
                    abort(404)
                if not title or not notes:
                    flash("A note title and note content are required.", "danger")
                else:
                    db.execute("INSERT INTO study_materials (topic_id, title, notes) VALUES (?, ?, ?)", (topic_id, title[:120], notes))
                    db.commit()
                    flash("Study note saved.", "success")
            elif action == "delete_material":
                material_id = request.form.get("material_id", type=int)
                db.execute(
                    """DELETE FROM study_materials WHERE id = ? AND topic_id IN
                       (SELECT t.id FROM topics t JOIN subjects s ON s.id = t.subject_id WHERE s.user_id = ?)""",
                    (material_id, g.user["id"]),
                )
                db.commit()
                flash("Study note deleted.", "success")
            else:
                abort(400, description="Unknown study-material action.")
            return redirect(url_for("study_materials"))
        subjects = db.execute(
            """SELECT s.*, (SELECT COUNT(*) FROM topics t WHERE t.subject_id = s.id) AS topic_count
               FROM subjects s WHERE s.user_id = ? ORDER BY s.name""", (g.user["id"],)
        ).fetchall()
        topic_rows = db.execute(
            """SELECT t.*, s.name AS subject_name FROM topics t JOIN subjects s ON s.id = t.subject_id
               WHERE s.user_id = ? ORDER BY s.name, t.name""", (g.user["id"],)
        ).fetchall()
        materials = db.execute(
            """SELECT m.*, t.name AS topic_name, s.name AS subject_name FROM study_materials m
               JOIN topics t ON t.id = m.topic_id JOIN subjects s ON s.id = t.subject_id
               WHERE s.user_id = ? ORDER BY m.updated_at DESC""", (g.user["id"],)
        ).fetchall()
        return render_template("study_materials.html", subjects=subjects, topics=topic_rows, materials=materials)

    @app.route("/exam", methods=("GET", "POST"))
    @login_required
    def exam_practice():
        db = get_db()
        if request.method == "POST":
            subject_id = request.form.get("subject_id", type=int)
            subject = owned_subject(subject_id) if subject_id else None
            count = request.form.get("count", type=int)
            if not subject or count not in range(3, 11):
                flash("Choose a subject and between 3 and 10 questions.", "danger")
                return redirect(url_for("exam_practice"))
            rows = db.execute(
                "SELECT * FROM questions WHERE user_id = ? AND subject_id = ? ORDER BY RANDOM() LIMIT ?",
                (g.user["id"], subject_id, count),
            ).fetchall()
            if len(rows) < count:
                bank = generate_questions(subject["name"], "general", "Medium", count - len(rows))
                for question in bank:
                    cursor = db.execute(
                        """INSERT INTO questions
                           (user_id, subject_id, topic, difficulty, prompt, options_json, answer_index, explanation)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (g.user["id"], subject_id, question["topic"], question["difficulty"], question["prompt"],
                         json.dumps(question["options"]), question["answer_index"], question["explanation"]),
                    )
                    rows = list(rows) + [db.execute("SELECT * FROM questions WHERE id = ?", (cursor.lastrowid,)).fetchone()]
                db.commit()
            exam_id = secrets.token_urlsafe(18)
            session["active_exam"] = {
                "id": exam_id, "subject_id": subject_id, "question_ids": [row["id"] for row in rows],
                "started_at": int(time.time()),
            }
            return redirect(url_for("exam_practice"))
        exam = session.get("active_exam")
        if exam:
            rows = db.execute(
                "SELECT * FROM questions WHERE user_id = ? AND id IN ({})".format(",".join("?" for _ in exam["question_ids"])),
                [g.user["id"], *exam["question_ids"]],
            ).fetchall()
            by_id = {row["id"]: row for row in rows}
            questions = []
            for question_id in exam["question_ids"]:
                row = by_id.get(question_id)
                if row:
                    questions.append(dict(row, options=json.loads(row["options_json"])))
            subject = owned_subject(exam["subject_id"])
            return render_template(
                "exam_practice.html", subjects=[], exam=exam, questions=questions,
                subject=subject, remaining=max(0, 900 - (int(time.time()) - exam["started_at"])),
            )
        subjects = db.execute("SELECT * FROM subjects WHERE user_id = ? ORDER BY name", (g.user["id"],)).fetchall()
        return render_template("exam_practice.html", subjects=subjects, exam=None, questions=[], subject=None, remaining=900)

    @app.route("/exam/submit", methods=("POST",))
    @login_required
    def submit_exam():
        exam = session.get("active_exam")
        if not exam or request.form.get("exam_id") != exam["id"]:
            flash("That exam is no longer active. Start a new practice exam.", "warning")
            return redirect(url_for("exam_practice"))
        db = get_db()
        rows = db.execute(
            "SELECT * FROM questions WHERE user_id = ? AND id IN ({})".format(",".join("?" for _ in exam["question_ids"])),
            [g.user["id"], *exam["question_ids"]],
        ).fetchall()
        by_id = {row["id"]: row for row in rows}
        answers = []
        correct = 0
        for question_id in exam["question_ids"]:
            question = by_id.get(question_id)
            if not question:
                continue
            raw = request.form.get(f"question_{question_id}", "")
            selected = int(raw) if raw.isdigit() and 0 <= int(raw) < 4 else None
            is_correct = selected == question["answer_index"]
            correct += int(is_correct)
            answers.append({
                "question_id": question_id, "prompt": question["prompt"],
                "options": json.loads(question["options_json"]), "selected": selected,
                "answer_index": question["answer_index"], "explanation": question["explanation"],
                "correct": is_correct,
            })
        if not answers:
            abort(400, description="This exam has no available questions.")
        percentage = round(100 * correct / len(answers), 1)
        cursor = db.execute(
            """INSERT INTO exam_results
               (user_id, subject_id, total_questions, correct_answers, percentage, answers_json)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (g.user["id"], exam["subject_id"], len(answers), correct, percentage, json.dumps(answers)),
        )
        db.commit()
        session.pop("active_exam", None)
        return redirect(url_for("exam_result", result_id=cursor.lastrowid))

    @app.route("/result/<int:result_id>")
    @login_required
    def exam_result(result_id):
        result = get_db().execute(
            """SELECT er.*, s.name AS subject_name FROM exam_results er
               JOIN subjects s ON s.id = er.subject_id WHERE er.id = ? AND er.user_id = ?""",
            (result_id, g.user["id"]),
        ).fetchone()
        if result is None:
            abort(404)
        return render_template("result.html", result=result, answers=json.loads(result["answers_json"]))

    @app.route("/history")
    @login_required
    def exam_history():
        results = get_db().execute(
            """SELECT er.*, s.name AS subject_name FROM exam_results er
               JOIN subjects s ON s.id = er.subject_id WHERE er.user_id = ? ORDER BY er.created_at DESC""",
            (g.user["id"],),
        ).fetchall()
        return render_template("history.html", results=results)

    @app.route("/profile", methods=("GET", "POST"))
    @login_required
    def profile():
        db = get_db()
        if request.method == "POST":
            action = request.form.get("action")
            if action == "update_profile":
                name = request.form.get("name", "").strip()
                email = request.form.get("email", "").strip().lower()
                if len(name) < 2 or len(name) > 80 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                    flash("Enter a valid name and email address.", "danger")
                else:
                    try:
                        db.execute("UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, g.user["id"]))
                        db.commit()
                        flash("Profile updated.", "success")
                    except sqlite3.IntegrityError:
                        flash("That email address is already in use.", "danger")
            elif action == "change_password":
                current = request.form.get("current_password", "")
                new = request.form.get("new_password", "")
                confirm = request.form.get("confirm_password", "")
                account = db.execute("SELECT password_hash FROM users WHERE id = ?", (g.user["id"],)).fetchone()
                if not check_password_hash(account["password_hash"], current):
                    flash("Current password is incorrect.", "danger")
                elif len(new) < 8:
                    flash("New password must be at least 8 characters.", "danger")
                elif new != confirm:
                    flash("New passwords do not match.", "danger")
                else:
                    db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), g.user["id"]))
                    db.commit()
                    flash("Password changed successfully.", "success")
            else:
                abort(400, description="Unknown profile action.")
            return redirect(url_for("profile"))
        account = db.execute("SELECT name, email, created_at FROM users WHERE id = ?", (g.user["id"],)).fetchone()
        return render_template("profile.html", account=account)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="The page or record you requested could not be found."), 404

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, message=getattr(error, "description", "The request could not be processed.")), 400

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
