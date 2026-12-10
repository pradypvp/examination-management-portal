from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'examiner', 'student'
    is_approved = db.Column(db.Boolean, nullable=False, default=True)
    security_question = db.Column(db.String(255), nullable=True)
    security_answer_hash = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    assignments = db.relationship(
        "ExaminerAssignment",
        back_populates="examiner",
        cascade="all, delete-orphan",
    )
    slots = db.relationship(
        "Slot",
        back_populates="examiner",
        cascade="all, delete-orphan",
    )
    bookings = db.relationship(
        "Booking",
        back_populates="student",
        cascade="all, delete-orphan",
    )


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)

    examinations = db.relationship(
        "Examination",
        back_populates="course",
        cascade="all, delete-orphan",
    )


class Examination(db.Model):
    __tablename__ = "examinations"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    slot_creation_open = db.Column(db.Boolean, nullable=False, default=False)
    booking_open = db.Column(db.Boolean, nullable=False, default=False)
    booking_deadline = db.Column(db.DateTime, nullable=True)
    results_published = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    course = db.relationship("Course", back_populates="examinations")
    examiner_assignments = db.relationship(
        "ExaminerAssignment",
        back_populates="examination",
        cascade="all, delete-orphan",
    )
    rubrics = db.relationship(
        "Rubric",
        back_populates="examination",
        cascade="all, delete-orphan",
    )
    slots = db.relationship(
        "Slot",
        back_populates="examination",
        cascade="all, delete-orphan",
    )
    bookings = db.relationship(
        "Booking",
        back_populates="examination",
        cascade="all, delete-orphan",
    )


class ExaminerAssignment(db.Model):
    __tablename__ = "examiner_assignments"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examinations.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    examination = db.relationship("Examination", back_populates="examiner_assignments")
    examiner = db.relationship("User", back_populates="assignments")


class Rubric(db.Model):
    __tablename__ = "rubrics"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examinations.id"), nullable=False)
    criterion_name = db.Column(db.String(120), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)

    examination = db.relationship("Examination", back_populates="rubrics")
    evaluation_marks = db.relationship(
        "EvaluationMark",
        back_populates="rubric",
        cascade="all, delete-orphan",
    )


class Slot(db.Model):
    __tablename__ = "slots"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examinations.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=1)
    is_full = db.Column(db.Boolean, nullable=False, default=False)
    location_or_link = db.Column(db.String(200), nullable=True)

    examination = db.relationship("Examination", back_populates="slots")
    examiner = db.relationship("User", back_populates="slots")
    bookings = db.relationship(
        "Booking",
        back_populates="slot",
        cascade="all, delete-orphan",
    )


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    examination_id = db.Column(db.Integer, db.ForeignKey("examinations.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("slots.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Booked")  # 'Booked', 'Cancelled', 'Evaluated'
    remarks = db.Column(db.Text, nullable=True)
    total_marks = db.Column(db.Integer, nullable=True)
    booked_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    student = db.relationship("User", back_populates="bookings")
    examination = db.relationship("Examination", back_populates="bookings")
    slot = db.relationship("Slot", back_populates="bookings")
    evaluation_marks = db.relationship(
        "EvaluationMark",
        back_populates="booking",
        cascade="all, delete-orphan",
    )


class EvaluationMark(db.Model):
    __tablename__ = "evaluation_marks"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False)
    rubric_id = db.Column(db.Integer, db.ForeignKey("rubrics.id"), nullable=False)
    marks_awarded = db.Column(db.Integer, nullable=False, default=0)

    booking = db.relationship("Booking", back_populates="evaluation_marks")
    rubric = db.relationship("Rubric", back_populates="evaluation_marks")

