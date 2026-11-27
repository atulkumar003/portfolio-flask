import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE, "..", "frontend", "templates"),
    static_folder=os.path.join(BASE, "..", "frontend", "static"),
)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE, "portfolio.db")
db = SQLAlchemy(app)


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    tech = db.Column(db.String(200), nullable=False)  # comma separated
    github_url = db.Column(db.String(250))


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), nullable=False)
    category = db.Column(db.String(60), nullable=False)


class Certificate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    issuer = db.Column(db.String(120), nullable=False)
    year = db.Column(db.String(20), nullable=False)


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def seed():
    """Fill the database the first time the app runs."""
    if not Project.query.first():
        db.session.add(Project(
            title="Examination Management Portal",
            description="A Flask web app with three roles. Admins manage courses, exams, slots and rubrics. "
                        "Students book exam slots. Examiners evaluate students against rubrics.",
            tech="Python,Flask,SQLAlchemy,SQLite,Jinja2,Bootstrap",
            github_url="https://github.com/atulkumar003/emp"))
    if not Skill.query.first():
        data = {
            "Programming": ["Python", "C", "C++", "JavaScript"],
            "Web": ["Flask", "HTML", "CSS", "Bootstrap"],
            "Data": ["SQL", "Statistics"],
        }
        for cat, names in data.items():
            for n in names:
                db.session.add(Skill(name=n, category=cat))
    if not Certificate.query.first():
        db.session.add(Certificate(
            title="Foundational Level in Programming and Data Science",
            issuer="IIT Madras", year="May 2026"))
    db.session.commit()


with app.app_context():
    db.create_all()
    seed()


@app.route("/")
def index():
    skills = {}
    for s in Skill.query.order_by(Skill.id).all():
        skills.setdefault(s.category, []).append(s.name)
    return render_template(
        "index.html",
        projects=Project.query.order_by(Project.id).all(),
        skills=skills,
        certificates=Certificate.query.order_by(Certificate.id).all(),
    )


@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    body = request.form.get("body", "").strip()
    if not name or "@" not in email or not body:
        flash("Please fill in your name, a valid email and a message.", "danger")
    else:
        db.session.add(Message(name=name, email=email, body=body))
        db.session.commit()
        flash("Thanks, your message was sent.", "success")
    return redirect(url_for("index") + "#contact")


@app.route("/admin/messages")
def admin_messages():
    key = os.environ.get("ADMIN_KEY")
    if not key or request.args.get("key") != key:
        abort(404)
    msgs = Message.query.order_by(Message.created_at.desc()).all()
    return render_template("messages.html", msgs=msgs)


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
