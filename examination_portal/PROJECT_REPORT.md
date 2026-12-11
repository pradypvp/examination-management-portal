# Examination Management Portal — Project Report (MAD-1)

## 1. Problem Statement & Overview
Managing viva, oral, and practical examinations manually leads to scheduling clashes, overbooked time slots, inconsistent grading criteria, and delayed communication of marks. The **Examination Management Portal** solves this with a role-based web application supporting **Admin**, **Examiner**, and **Student** workflows using **Flask, SQLite, SQLAlchemy, Jinja2, HTML5, and CSS3**, without relying on JavaScript for core functionality.

---

## 2. Technology Stack & Architecture
- **Backend:** Python 3, Flask, Werkzeug (`generate_password_hash`, `check_password_hash`)
- **Database & ORM:** SQLite (`instance/portal.db`) via Flask-SQLAlchemy
- **Frontend:** Semantic HTML5, Jinja2 template inheritance (`base.html`), modular CSS3 (`static/css/common.css`, `static/css/base.css`, and dedicated per-page CSS files)
- **Session & Security:** Signed Flask `session` cookies for authentication, role checks (`check_access`), and password-recovery verification gating

---

## 3. Database Design & ER Diagram

All 8 tables are created programmatically in `models.py` using `db.create_all()`.

```mermaid
erDiagram
    USERS ||--o{ EXAMINER_ASSIGNMENTS : "assigned_as"
    USERS ||--o{ SLOTS : "conducts"
    USERS ||--o{ BOOKINGS : "books"
    COURSES ||--o{ EXAMINATIONS : "contains"
    EXAMINATIONS ||--o{ EXAMINER_ASSIGNMENTS : "has"
    EXAMINATIONS ||--o{ RUBRICS : "defines"
    EXAMINATIONS ||--o{ SLOTS : "schedules"
    EXAMINATIONS ||--o{ BOOKINGS : "receives"
    SLOTS ||--o{ BOOKINGS : "holds"
    BOOKINGS ||--o{ EVALUATION_MARKS : "scores"
    RUBRICS ||--o{ EVALUATION_MARKS : "graded_under"
```

| Table | Primary Key | Foreign Keys | Key Columns |
|---|---|---|---|
| `users` | `id` | — | `full_name`, `email`, `password_hash`, `role`, `is_approved`, `security_question`, `security_answer_hash` |
| `courses` | `id` | — | `code`, `name`, `description` |
| `examinations` | `id` | `course_id` → `courses.id` | `title`, `slot_creation_open`, `booking_open`, `booking_deadline`, `results_published` |
| `examiner_assignments` | `id` | `examination_id`, `examiner_id` | Links approved examiners to exams |
| `rubrics` | `id` | `examination_id` | `criterion_name`, `max_marks` |
| `slots` | `id` | `examination_id`, `examiner_id` | `slot_date`, `start_time`, `end_time`, `capacity`, `is_full`, `location_or_link` |
| `bookings` | `id` | `student_id`, `examination_id`, `slot_id` | `status`, `total_marks`, `remarks`, `booked_at` |
| `evaluation_marks` | `id` | `booking_id`, `rubric_id` | `marks_awarded` |

---

## 4. Core Features & Business Rules Enforced
1. **Role-Based Access:** Every route enforces `check_access("admin" | "examiner" | "student")`. Examiners cannot log in until `is_approved` is toggled by Admin.
2. **Slot Creation & Editing Rules:** Examiners can create slots only for assigned exams where `slot_creation_open` is `True`, and can edit/delete slots only before `booking_open` starts and while zero active bookings exist.
3. **Booking & Capacity Rules:** Students can book only when `booking_open` is `True` and before `booking_deadline`. Duplicate active bookings for the same exam are blocked. `update_slot_full_status()` automatically sets `slot.is_full` when active bookings reach `capacity`.
4. **Cancellations & Rescheduling:** Students can cancel active bookings before `booking_deadline`, automatically freeing the seat. Admin can reschedule active bookings to open slots of the same exam and reassign slot examiners before evaluation.
5. **Rubric Evaluation & Result Publishing:** Examiners can evaluate only students booked into their own slots (`0 <= marks <= max_marks`). Students see scores, rubric breakdowns, and remarks only after Admin sets `results_published = True`.
6. **Password Recovery:** Uses normalized, hashed security answers, non-revealing email lookup messages, a 3-attempt verification limit, and session-gated `/reset-password`.


---

## 5. Honest AI / LLM Usage Declaration
This project was developed incrementally with an AI coding tutor/assistant used for:
- Structuring the Flask application, SQLAlchemy models, HTML5/Jinja2 templates, and modular CSS files.
- Explaining Flask routes, session management, hashing, and business-rule validations.
- Designing automated test checks and drafting documentation outlines.

All code was reviewed step-by-step across milestones, tested locally against `instance/portal.db`, and understood for independent explanation and modification during the viva.

