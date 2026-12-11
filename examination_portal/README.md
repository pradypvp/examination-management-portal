# Examination Management Portal (MAD-1)

A beginner-friendly full-stack web application built with **Python, Flask, SQLite, SQLAlchemy, HTML5, Jinja2, and CSS3** (no JavaScript required for core functionality).

---

## Features

- **Authentication & Password Recovery**
  - Single `users` table with role-based access (`admin`, `examiner`, `student`)
  - Hashed passwords and security answers using `werkzeug.security`
  - Registration with 5 predefined security questions or a custom question
  - Session-guarded Forgot Password & Reset Password flow with a 3-attempt limit
- **Admin**
  - Pre-existing admin account seeded automatically (`admin@portal.com` / `admin123`)
  - Approve or revoke Examiner registrations
  - Create, search, edit, and delete Courses and Examinations
  - Open/close Examiner Slot Creation, Student Booking, and Result Publication
  - Assign/remove Examiners and manage Examination Rubrics
  - Search records, view all slots & bookings, change slot Examiners, and reschedule bookings
- **Examiner**
  - View assigned examinations and pending evaluations
  - Create slots during the open slot-creation period
  - Edit or remove slots before student booking starts
  - Evaluate students booked into their own slots using rubrics and remarks
- **Student**
  - View and search examinations
  - Book available slots (prevents duplicate exam bookings and respects slot capacity)
  - Cancel active bookings before the deadline
  - View examination schedule, booking history, and published results with rubric breakdowns
  - Edit profile details and optionally update password

---

## Setup & Running Locally (Windows PowerShell)

1. Navigate into the project directory:
   ```powershell
   cd examination_portal
   ```
2. Create and activate a virtual environment (if not already created):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run the application:
   ```powershell
   python app.py
   ```
5. Open your browser at `http://127.0.0.1:5000/`.

On startup, Flask automatically initializes `instance/portal.db`, runs safe schema checks, and creates the default Admin account:
- **Email:** `admin@portal.com`
- **Password:** `admin123`

---

## Project Structure

```text
examination_portal/
├── app.py
├── models.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT.md
├── instance/
│   └── portal.db
├── static/
│   └── css/
│       ├── common.css
│       ├── base.css
│       ├── admin.css
│       ├── examiner.css
│       ├── student.css
│       ├── login.css
│       ├── register.css
│       ├── forgot_password.css
│       ├── reset_password.css
│       ├── courses.css
│       ├── examinations.css
│       ├── slots.css
│       ├── results.css
│       └── profile.css
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    ├── forgot_password.html
    ├── reset_password.html
    ├── admin.html
    ├── examiner.html
    ├── student.html
    ├── courses.html
    ├── examinations.html
    ├── slots.html
    ├── results.html
    └── profile.html
```

