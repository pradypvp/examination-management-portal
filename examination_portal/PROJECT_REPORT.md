# Examination Management Portal — Project Report (MAD-1)

## 1. Problem Statement & Overview
Managing viva, oral, and practical examinations manually leads to scheduling clashes, overbooked time slots, inconsistent grading criteria, and delayed communication of marks. The **Examination Management Portal** solves this with a role-based web application supporting **Admin**, **Examiner**, and **Student** workflows using **Python, Flask, SQLite, SQLAlchemy, Jinja2, HTML5, and CSS3**, without relying on JavaScript for core functionality.

---

## 2. Technology Stack & Architecture
- **Backend:** Python 3, Flask, Werkzeug (`generate_password_hash`, `check_password_hash`)
- **Database & ORM:** SQLite (`instance/portal.db`) via Flask-SQLAlchemy
- **Frontend:** Semantic HTML5, Jinja2 template inheritance (`base.html`), modular CSS3 (`static/css/common.css`, `static/css/base.css`, and dedicated per-page CSS files)
- **Session & Security:** Signed Flask `session` cookies for authentication, role checks (`check_access`), and session-gated password recovery

---

## 3. Database Design & ER Diagram

All 8 tables are created programmatically in `models.py` using `db.create_all()`, with a safe startup migration (`ensure_user_security_columns`) for adding nullable columns without losing existing records.

![ER Diagram](screenshots/er_diagram.png)

```mermaid
erDiagram
    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        string role
        bool is_approved
        string security_question
        string security_answer_hash
        datetime created_at
    }
    COURSES {
        int id PK
        string code UK
        string name
        text description
    }
    EXAMINATIONS {
        int id PK
        int course_id FK
        string title
        text description
        bool slot_creation_open
        bool booking_open
        datetime booking_deadline
        bool results_published
        datetime created_at
    }
    EXAMINER_ASSIGNMENTS {
        int id PK
        int examination_id FK
        int examiner_id FK
    }
    RUBRICS {
        int id PK
        int examination_id FK
        string criterion_name
        int max_marks
    }
    SLOTS {
        int id PK
        int examination_id FK
        int examiner_id FK
        date slot_date
        time start_time
        time end_time
        int capacity
        bool is_full
        string location_or_link
    }
    BOOKINGS {
        int id PK
        int student_id FK
        int examination_id FK
        int slot_id FK
        string status
        text remarks
        int total_marks
        datetime booked_at
    }
    EVALUATION_MARKS {
        int id PK
        int booking_id FK
        int rubric_id FK
        int marks_awarded
    }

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
| `users` | `id` | — | `full_name`, `email`, `password_hash`, `role`, `is_approved`, `security_question`, `security_answer_hash`, `created_at` |
| `courses` | `id` | — | `code`, `name`, `description` |
| `examinations` | `id` | `course_id` → `courses.id` | `title`, `description`, `slot_creation_open`, `booking_open`, `booking_deadline`, `results_published`, `created_at` |
| `examiner_assignments` | `id` | `examination_id`, `examiner_id` | Links approved examiners to examinations |
| `rubrics` | `id` | `examination_id` | `criterion_name`, `max_marks` |
| `slots` | `id` | `examination_id`, `examiner_id` | `slot_date`, `start_time`, `end_time`, `capacity`, `is_full`, `location_or_link` |
| `bookings` | `id` | `student_id`, `examination_id`, `slot_id` | `status`, `total_marks`, `remarks`, `booked_at` |
| `evaluation_marks` | `id` | `booking_id`, `rubric_id` | `marks_awarded` |

---

## 4. Core Features & Business Rules Enforced
1. **Authentication & Password Recovery:** Single `users` table with pre-seeded Admin (`admin@portal.com`, no public Admin registration). Examiners require Admin approval (`is_approved`) before login. Registration captures a predefined or custom security question with normalized, hashed answers; recovery limits wrong attempts to 3 and uses session-gated `/reset-password`.
2. **Admin Functionalities:** Dashboard shows total courses, examinations, examiners (with pending count), examination slots, students, and active bookings, plus global search. Admin manages courses, examinations, rubrics, examiner approvals/assignments, slot-creation and booking toggles, result publication, slot examiner changes, and booking rescheduling.
3. **Examiner Functionalities:** Dashboard displays assigned examinations, created slots, booked students, and pending evaluations. Examiners create slots only when `slot_creation_open` is `True`, edit/remove slots only before `booking_open` and before any bookings exist, and evaluate only students booked into their own slots (`0 <= marks <= max_marks`).
4. **Student Functionalities:** Dashboard displays upcoming booked schedules, available examinations, available examination slots, booking history, and published results count. Students search exams, book slots (preventing duplicate active bookings per exam and overbooking via `update_slot_full_status()`), cancel before `booking_deadline`, edit their profile (`/student/profile`), and view published rubric scores and remarks.

---

## 5. Honest AI / LLM Usage Declaration
This project was developed incrementally with an AI coding tutor/assistant used for:
- Structuring the Flask application, SQLAlchemy models, HTML5/Jinja2 templates, and modular CSS files.
- Explaining Flask routes, session management, hashing, and business-rule validations.
- Designing automated test checks, ER diagram generation, and drafting documentation outlines.

All code was reviewed step-by-step across milestones, tested locally against `instance/portal.db`, and understood for independent explanation and modification during the viva.
