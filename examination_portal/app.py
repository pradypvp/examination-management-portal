from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, session, url_for
from sqlalchemy import inspect, text
from werkzeug.security import check_password_hash, generate_password_hash
from models import (
    db,
    User,
    Course,
    Examination,
    ExaminerAssignment,
    Rubric,
    Slot,
    Booking,
    EvaluationMark,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-key-change-later"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///portal.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

PREDEFINED_SECURITY_QUESTIONS = [
    "What was the name of your first school?",
    "What was your childhood nickname?",
    "What was the name of your first pet?",
    "Who was your favourite teacher?",
    "What is your favourite childhood memory?",
]


def normalize_answer(answer):
    return " ".join(answer.strip().lower().split())


def ensure_user_security_columns():
    inspector = inspect(db.engine)
    existing_columns = [col["name"] for col in inspector.get_columns("users")]
    with db.engine.begin() as conn:
        if "security_question" not in existing_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN security_question VARCHAR(255)"))
        if "security_answer_hash" not in existing_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN security_answer_hash VARCHAR(255)"))


def create_tables_and_admin():
    db.create_all()
    ensure_user_security_columns()
    admin = User.query.filter_by(role="admin").first()
    if not admin:
        admin = User(
            full_name="System Admin",
            email="admin@portal.com",
            password_hash=generate_password_hash("admin123"),
            role="admin",
            is_approved=True,
        )
        db.session.add(admin)
        db.session.commit()


def check_access(allowed_role):
    if "user_id" not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for("login"))
    if session.get("user_role") != allowed_role:
        flash("You do not have permission to access that page.", "danger")
        return redirect(url_for("home"))
    return None


with app.app_context():
    create_tables_and_admin()


@app.route("/")
def home():
    role = session.get("user_role")
    if role == "admin":
        return redirect(url_for("admin_dashboard"))
    if role == "examiner":
        return redirect(url_for("examiner_dashboard"))
    if role == "student":
        return redirect(url_for("student_dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

        if user.role == "examiner" and not user.is_approved:
            flash("Your examiner account is waiting for Admin approval.", "warning")
            return redirect(url_for("login"))

        session["user_id"] = user.id
        session["user_name"] = user.full_name
        session["user_role"] = user.role
        flash(f"Welcome back, {user.full_name}!", "success")
        return redirect(url_for("home"))

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")
        question_choice = request.form.get("security_question_choice", "").strip()
        custom_question = request.form.get("custom_question", "").strip()
        security_answer = request.form.get("security_answer", "")

        if not full_name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        if role not in ("student", "examiner"):
            flash("Invalid role selected.", "danger")
            return redirect(url_for("register"))

        if question_choice == "other":
            security_question = custom_question
        elif question_choice in PREDEFINED_SECURITY_QUESTIONS:
            security_question = question_choice
        else:
            flash("Please select a valid security question.", "danger")
            return redirect(url_for("register"))

        if not security_question:
            flash("Please enter your custom security question.", "danger")
            return redirect(url_for("register"))

        normalized_answer = normalize_answer(security_answer)
        if not normalized_answer:
            flash("Security answer is required.", "danger")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("An account with that email already exists.", "danger")
            return redirect(url_for("register"))

        is_approved = role == "student"
        new_user = User(
            full_name=full_name,
            email=email,
            password_hash=generate_password_hash(password),
            role=role,
            is_approved=is_approved,
            security_question=security_question,
            security_answer_hash=generate_password_hash(normalized_answer),
        )
        db.session.add(new_user)
        db.session.commit()

        if role == "examiner":
            flash("Registered! Please wait for Admin approval before logging in.", "info")
        else:
            flash("Registration successful! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", security_questions=PREDEFINED_SECURITY_QUESTIONS)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


def clear_reset_session():
    session.pop("reset_email", None)
    session.pop("reset_user_id", None)
    session.pop("reset_attempts", None)
    session.pop("reset_verified", None)


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    max_attempts = 3

    if request.args.get("reset") == "1":
        clear_reset_session()
        return redirect(url_for("forgot_password"))

    if request.method == "POST":
        step = request.form.get("step", "")

        if step == "email":
            email = request.form.get("email", "").strip().lower()
            user = User.query.filter_by(email=email).first()

            if not user or not user.security_question or not user.security_answer_hash:
                flash(
                    "Unable to start password recovery for this email. "
                    "Please check the address or ensure a security question is set.",
                    "warning",
                )
                return redirect(url_for("forgot_password"))

            session["reset_email"] = user.email
            session["reset_attempts"] = 0
            session["reset_verified"] = False
            session.pop("reset_user_id", None)
            return redirect(url_for("forgot_password"))

        if step == "verify":
            reset_email = session.get("reset_email")
            if not reset_email:
                flash("Please enter your email first.", "warning")
                return redirect(url_for("forgot_password"))

            user = User.query.filter_by(email=reset_email).first()
            if not user or not user.security_question or not user.security_answer_hash:
                clear_reset_session()
                flash("Password recovery is unavailable for this account.", "danger")
                return redirect(url_for("forgot_password"))

            answer = request.form.get("security_answer", "")
            normalized = normalize_answer(answer)

            if check_password_hash(user.security_answer_hash, normalized):
                session["reset_verified"] = True
                session["reset_user_id"] = user.id
                flash("Security answer verified. Please enter your new password.", "success")
                return redirect(url_for("reset_password"))

            attempts = session.get("reset_attempts", 0) + 1
            session["reset_attempts"] = attempts
            remaining = max_attempts - attempts

            if remaining <= 0:
                clear_reset_session()
                flash("Too many incorrect attempts. Password recovery has been cancelled.", "danger")
                return redirect(url_for("login"))

            flash(f"Incorrect security answer. {remaining} attempt(s) remaining.", "danger")
            return redirect(url_for("forgot_password"))

    reset_email = session.get("reset_email")
    security_question = None
    if reset_email:
        user = User.query.filter_by(email=reset_email).first()
        if user and user.security_question:
            security_question = user.security_question
        else:
            clear_reset_session()

    return render_template(
        "forgot_password.html",
        security_question=security_question,
        reset_email=session.get("reset_email"),
    )


@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if not session.get("reset_verified") or not session.get("reset_user_id"):
        flash("Please verify your security question first.", "warning")
        return redirect(url_for("forgot_password"))

    user = db.session.get(User, session.get("reset_user_id"))
    if not user:
        clear_reset_session()
        flash("Account not found. Please start again.", "danger")
        return redirect(url_for("forgot_password"))

    if request.method == "POST":
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(new_password) < 4:
            flash("Password must be at least 4 characters long.", "danger")
            return redirect(url_for("reset_password"))

        if new_password != confirm_password:
            flash("Passwords do not match. Please try again.", "danger")
            return redirect(url_for("reset_password"))

        user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        clear_reset_session()

        flash("Your password has been updated! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("reset_password.html")


def parse_deadline(deadline_text):
    if not deadline_text:
        return None
    try:
        return datetime.strptime(deadline_text, "%Y-%m-%dT%H:%M")
    except ValueError:
        return None


@app.route("/admin")
def admin_dashboard():
    deny = check_access("admin")
    if deny:
        return deny

    search_query = request.args.get("q", "").strip()
    examiners = User.query.filter_by(role="examiner").order_by(User.created_at.desc()).all()

    stats = {
        "courses": Course.query.count(),
        "examinations": Examination.query.count(),
        "examiners": len(examiners),
        "pending_examiners": sum(1 for e in examiners if not e.is_approved),
        "students": User.query.filter_by(role="student").count(),
        "bookings": Booking.query.filter(Booking.status != "Cancelled").count(),
    }

    matched_courses = []
    matched_exams = []
    matched_users = []
    if search_query:
        pattern = f"%{search_query}%"
        matched_courses = Course.query.filter(
            (Course.code.ilike(pattern)) | (Course.name.ilike(pattern))
        ).all()
        matched_exams = Examination.query.filter(Examination.title.ilike(pattern)).all()
        matched_users = User.query.filter(
            (User.full_name.ilike(pattern)) | (User.email.ilike(pattern))
        ).all()

    return render_template(
        "admin.html",
        stats=stats,
        examiners=examiners,
        search_query=search_query,
        matched_courses=matched_courses,
        matched_exams=matched_exams,
        matched_users=matched_users,
    )


@app.route("/admin/examiners/<int:user_id>/toggle", methods=["POST"])
def admin_toggle_examiner(user_id):
    deny = check_access("admin")
    if deny:
        return deny

    examiner = db.session.get(User, user_id)
    if not examiner or examiner.role != "examiner":
        flash("Examiner not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    examiner.is_approved = not examiner.is_approved
    db.session.commit()
    status_text = "approved" if examiner.is_approved else "revoked"
    flash(f"Examiner {examiner.full_name} {status_text}.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/courses", methods=["GET", "POST"])
def admin_courses():
    deny = check_access("admin")
    if deny:
        return deny

    if request.method == "POST":
        code = request.form.get("code", "").strip().upper()
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()

        if not code or not name:
            flash("Course code and name are required.", "danger")
            return redirect(url_for("admin_courses"))

        if Course.query.filter_by(code=code).first():
            flash("A course with that code already exists.", "danger")
            return redirect(url_for("admin_courses"))

        db.session.add(Course(code=code, name=name, description=description))
        db.session.commit()
        flash(f"Course {code} created.", "success")
        return redirect(url_for("admin_courses"))

    search_query = request.args.get("q", "").strip()
    query = Course.query
    if search_query:
        pattern = f"%{search_query}%"
        query = query.filter((Course.code.ilike(pattern)) | (Course.name.ilike(pattern)))
    courses = query.order_by(Course.code).all()

    edit_id = request.args.get("edit_id", type=int)
    edit_course = db.session.get(Course, edit_id) if edit_id else None

    return render_template(
        "courses.html",
        courses=courses,
        edit_course=edit_course,
        search_query=search_query,
    )


@app.route("/admin/courses/edit/<int:course_id>", methods=["POST"])
def admin_edit_course(course_id):
    deny = check_access("admin")
    if deny:
        return deny

    course = db.session.get(Course, course_id)
    if not course:
        flash("Course not found.", "danger")
        return redirect(url_for("admin_courses"))

    code = request.form.get("code", "").strip().upper()
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not code or not name:
        flash("Course code and name are required.", "danger")
        return redirect(url_for("admin_courses", edit_id=course.id))

    duplicate = Course.query.filter(Course.code == code, Course.id != course.id).first()
    if duplicate:
        flash("Another course already uses that code.", "danger")
        return redirect(url_for("admin_courses", edit_id=course.id))

    course.code = code
    course.name = name
    course.description = description
    db.session.commit()
    flash(f"Course {course.code} updated.", "success")
    return redirect(url_for("admin_courses"))


@app.route("/admin/courses/delete/<int:course_id>", methods=["POST"])
def admin_delete_course(course_id):
    deny = check_access("admin")
    if deny:
        return deny

    course = db.session.get(Course, course_id)
    if not course:
        flash("Course not found.", "danger")
        return redirect(url_for("admin_courses"))

    db.session.delete(course)
    db.session.commit()
    flash(f"Course {course.code} deleted.", "info")
    return redirect(url_for("admin_courses"))


@app.route("/admin/examinations", methods=["GET", "POST"])
def admin_examinations():
    deny = check_access("admin")
    if deny:
        return deny

    if request.method == "POST":
        course_id = request.form.get("course_id", type=int)
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        booking_deadline = parse_deadline(request.form.get("booking_deadline", "").strip())
        slot_creation_open = "slot_creation_open" in request.form
        booking_open = "booking_open" in request.form
        results_published = "results_published" in request.form

        if not course_id or not title:
            flash("Course and examination title are required.", "danger")
            return redirect(url_for("admin_examinations"))

        exam = Examination(
            course_id=course_id,
            title=title,
            description=description,
            booking_deadline=booking_deadline,
            slot_creation_open=slot_creation_open,
            booking_open=booking_open,
            results_published=results_published,
        )
        db.session.add(exam)
        db.session.commit()
        flash(f"Examination '{title}' created.", "success")
        return redirect(url_for("admin_examinations"))

    search_query = request.args.get("q", "").strip()
    query = Examination.query.join(Course)
    if search_query:
        pattern = f"%{search_query}%"
        query = query.filter(
            (Examination.title.ilike(pattern))
            | (Course.code.ilike(pattern))
            | (Course.name.ilike(pattern))
        )
    examinations = query.order_by(Examination.created_at.desc()).all()
    courses = Course.query.order_by(Course.code).all()

    edit_id = request.args.get("edit_id", type=int)
    edit_exam = db.session.get(Examination, edit_id) if edit_id else None

    manage_id = request.args.get("manage_id", type=int)
    manage_exam = db.session.get(Examination, manage_id) if manage_id else None
    approved_examiners = User.query.filter_by(role="examiner", is_approved=True).order_by(User.full_name).all()

    return render_template(
        "examinations.html",
        examinations=examinations,
        courses=courses,
        edit_exam=edit_exam,
        manage_exam=manage_exam,
        approved_examiners=approved_examiners,
        search_query=search_query,
    )


@app.route("/admin/examinations/edit/<int:exam_id>", methods=["POST"])
def admin_edit_examination(exam_id):
    deny = check_access("admin")
    if deny:
        return deny

    exam = db.session.get(Examination, exam_id)
    if not exam:
        flash("Examination not found.", "danger")
        return redirect(url_for("admin_examinations"))

    course_id = request.form.get("course_id", type=int)
    title = request.form.get("title", "").strip()
    if not course_id or not title:
        flash("Course and title are required.", "danger")
        return redirect(url_for("admin_examinations", edit_id=exam.id))

    exam.course_id = course_id
    exam.title = title
    exam.description = request.form.get("description", "").strip()
    exam.booking_deadline = parse_deadline(request.form.get("booking_deadline", "").strip())
    exam.slot_creation_open = "slot_creation_open" in request.form
    exam.booking_open = "booking_open" in request.form
    exam.results_published = "results_published" in request.form
    db.session.commit()
    flash(f"Examination '{exam.title}' updated.", "success")
    return redirect(url_for("admin_examinations"))


@app.route("/admin/examinations/delete/<int:exam_id>", methods=["POST"])
def admin_delete_examination(exam_id):
    deny = check_access("admin")
    if deny:
        return deny

    exam = db.session.get(Examination, exam_id)
    if not exam:
        flash("Examination not found.", "danger")
        return redirect(url_for("admin_examinations"))

    db.session.delete(exam)
    db.session.commit()
    flash(f"Examination '{exam.title}' deleted.", "info")
    return redirect(url_for("admin_examinations"))


@app.route("/admin/examinations/<int:exam_id>/toggle/<flag>", methods=["POST"])
def admin_toggle_exam_flag(exam_id, flag):
    deny = check_access("admin")
    if deny:
        return deny

    exam = db.session.get(Examination, exam_id)
    if not exam or flag not in ("slot_creation_open", "booking_open", "results_published"):
        flash("Invalid request.", "danger")
        return redirect(url_for("admin_examinations"))

    setattr(exam, flag, not getattr(exam, flag))
    db.session.commit()
    flash(f"Updated settings for '{exam.title}'.", "success")
    return redirect(url_for("admin_examinations"))


@app.route("/admin/examinations/<int:exam_id>/assign-examiner", methods=["POST"])
def admin_assign_examiner(exam_id):
    deny = check_access("admin")
    if deny:
        return deny

    exam = db.session.get(Examination, exam_id)
    examiner_id = request.form.get("examiner_id", type=int)
    examiner = db.session.get(User, examiner_id) if examiner_id else None

    if not exam or not examiner or examiner.role != "examiner" or not examiner.is_approved:
        flash("Please select an approved examiner.", "danger")
        return redirect(url_for("admin_examinations", manage_id=exam_id))

    already_assigned = ExaminerAssignment.query.filter_by(
        examination_id=exam.id, examiner_id=examiner.id
    ).first()
    if already_assigned:
        flash("That examiner is already assigned to this examination.", "warning")
    else:
        db.session.add(ExaminerAssignment(examination_id=exam.id, examiner_id=examiner.id))
        db.session.commit()
        flash(f"Assigned {examiner.full_name} to '{exam.title}'.", "success")

    return redirect(url_for("admin_examinations", manage_id=exam.id))


@app.route("/admin/assignments/remove/<int:assignment_id>", methods=["POST"])
def admin_remove_examiner(assignment_id):
    deny = check_access("admin")
    if deny:
        return deny

    assignment = db.session.get(ExaminerAssignment, assignment_id)
    if not assignment:
        flash("Assignment not found.", "danger")
        return redirect(url_for("admin_examinations"))

    exam_id = assignment.examination_id
    db.session.delete(assignment)
    db.session.commit()
    flash("Examiner removed from examination.", "info")
    return redirect(url_for("admin_examinations", manage_id=exam_id))


@app.route("/admin/examinations/<int:exam_id>/rubrics", methods=["POST"])
def admin_add_rubric(exam_id):
    deny = check_access("admin")
    if deny:
        return deny

    exam = db.session.get(Examination, exam_id)
    criterion_name = request.form.get("criterion_name", "").strip()
    max_marks = request.form.get("max_marks", type=int)

    if not exam or not criterion_name or not max_marks or max_marks < 1:
        flash("Criterion name and valid positive marks are required.", "danger")
        return redirect(url_for("admin_examinations", manage_id=exam_id))

    db.session.add(Rubric(examination_id=exam.id, criterion_name=criterion_name, max_marks=max_marks))
    db.session.commit()
    flash(f"Rubric '{criterion_name}' added.", "success")
    return redirect(url_for("admin_examinations", manage_id=exam.id))


@app.route("/admin/rubrics/delete/<int:rubric_id>", methods=["POST"])
def admin_delete_rubric(rubric_id):
    deny = check_access("admin")
    if deny:
        return deny

    rubric = db.session.get(Rubric, rubric_id)
    if not rubric:
        flash("Rubric not found.", "danger")
        return redirect(url_for("admin_examinations"))

    exam_id = rubric.examination_id
    db.session.delete(rubric)
    db.session.commit()
    flash("Rubric criterion deleted.", "info")
    return redirect(url_for("admin_examinations", manage_id=exam_id))


@app.route("/examiner")
def examiner_dashboard():
    deny = check_access("examiner")
    if deny:
        return deny
    return render_template("examiner.html")


@app.route("/student")
def student_dashboard():
    deny = check_access("student")
    if deny:
        return deny
    return render_template("student.html")


if __name__ == "__main__":
    app.run(debug=True)
