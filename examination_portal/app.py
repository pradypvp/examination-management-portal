from flask import Flask, render_template, session
from werkzeug.security import generate_password_hash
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


def create_tables_and_admin():
    db.create_all()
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


with app.app_context():
    create_tables_and_admin()


@app.route("/")
def home():
    return render_template("base.html")


if __name__ == "__main__":
    app.run(debug=True)
