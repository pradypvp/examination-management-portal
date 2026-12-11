# Examination Management Portal — Project Report (MAD-1)

## 1. Student & Submission Details
- **Student Name:** Pradyumna Krishnan
- **Roll Number / Student ID:** 25f2007053
- **Course:** Modern Application Development I (MAD-1)
- **Project Title:** Examination Management Portal (EMP)
- **Presentation Video (Google Drive Link):** [Paste Your Google Drive Link Here — Set Access to "Anyone with the link"]

---

## 2. Problem Statement & Approach
Managing viva, oral, and practical examinations manually using spreadsheets and emails leads to scheduling clashes, overbooked time slots, inconsistent grading criteria, and delayed communication of marks.

To solve this, I designed a role-based web application supporting **Admin**, **Examiner**, and **Student** workflows using **Python, Flask, SQLite, SQLAlchemy, Jinja2, HTML5, and CSS3**, without relying on JavaScript for core application logic. The database schema is created programmatically at startup via SQLAlchemy (`db.create_all()`), enforcing relational integrity and business rules directly inside Flask route controllers.

---

## 3. Frameworks, Libraries & Architecture
- **Backend:** Python 3, Flask, Werkzeug (`generate_password_hash`, `check_password_hash`)
- **Database & ORM:** SQLite (`instance/portal.db`) via Flask-SQLAlchemy
- **Frontend:** Semantic HTML5, Jinja2 template inheritance (`base.html`), modular CSS3 (`static/css/common.css`, `static/css/base.css`, and dedicated per-page stylesheets)
- **Session & Security:** Signed Flask `session` cookies for authentication, role-based access decorators/checks (`check_access`), and session-gated password recovery
- **API Resource Endpoints:** None — the application strictly follows a server-rendered Flask + Jinja2 architecture per project constraints.

---

## 4. Database Design & ER Diagram

All 8 tables are created programmatically in `models.py` using `db.create_all()`, with a safe startup migration (`ensure_user_security_columns`) for adding nullable columns without losing existing records.

![Examination Management Portal ER Diagram](screenshots/er_diagram.png)

| Table | Primary Key | Foreign Keys | Key Columns |
|---|---|---|---|
| `users` | `id` | — | `full_name`, `email`, `password_hash`, `role`, `is_approved`, `security_question`, `security_answer_hash`, `created_at` |
| `courses` | `id` | — | `code`, `name`, `description` |
| `examinations` | `id` | `course_id` → `courses.id` | `title`, `description`, `slot_creation_open`, `booking_open`, `booking_deadline`, `results_published`, `created_at` |
| `examiner_assignments` | `id` | `examination_id`, `examiner_id` | Links approved examiners to examinations |
| `rubrics` | `id` | `examination_id` | `criterion_name`, `max_marks` |
| `slots` | `id` | `examination_id`, `examiner_id` | `slot_date`, `start_time`, `end_time`, `capacity`, `is_full`, `location_or_link` |
| `bookings` | `id` | `student_id`, `examination_id`, `slot_id` | `status`, `total_marks`, `remarks`, `booked_at` |
| `evaluation_marks` | `id` | `booking_id`, `rubric_id` | `marks_awarded` |

---

## 5. Core Features, Business Rules & Known Limitations
1. **Authentication & Password Recovery:** Single `users` table with pre-seeded Admin (`admin@portal.com`, no public Admin registration). Examiners require Admin approval (`is_approved`) before login. Registration captures a security question with normalized, hashed answers; recovery limits wrong attempts to 3 and uses session-gated `/reset-password`.
2. **Admin Functionalities:** Dashboard shows total courses, examinations, examiners (with pending count), examination slots, students, and active bookings, plus global search. Admin manages courses, examinations, rubrics, examiner approvals/assignments, slot-creation and booking toggles, result publication, slot examiner changes, and booking rescheduling.
3. **Examiner Functionalities:** Dashboard displays assigned examinations, created slots, booked students, and pending evaluations. Examiners create slots only when `slot_creation_open` is `True`, edit/remove slots only before `booking_open` and before any bookings exist, and evaluate only students booked into their own slots (`0 <= marks <= max_marks`).
4. **Student Functionalities:** Dashboard displays upcoming booked schedules, available examinations, available examination slots, booking history, and published results count. Students search exams, book slots (preventing duplicate active bookings per exam and overbooking via `update_slot_full_status()`), cancel before `booking_deadline`, edit their profile (`/student/profile`), and view published rubric scores and remarks.
5. **Known Limitations:**
   - Workflow state transitions (opening evaluation and publishing results) are governed by manual Admin toggles rather than strict system-clock date locks.
   - Password recovery requires knowing the registered email address (no name-to-email lookup) to protect user privacy.

---

## 6. Honest AI / LLM Usage Declaration
This project was developed incrementally with an AI coding assistant used for:
- Structuring the Flask application, SQLAlchemy models, HTML5/Jinja2 templates, and modular CSS files (~20–25% scaffolding assistance across backend routes, templates, and styling).
- Explaining Flask routes, session management, password hashing, and business-rule validations.
- Designing automated test checks, ER diagram layout, and documentation outlines.

All code was reviewed step-by-step across milestones, tested locally against `instance/portal.db`, and understood for independent explanation and live modification during the viva.