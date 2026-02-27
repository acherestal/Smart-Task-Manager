import os
from datetime import datetime, date

from dotenv import load_dotenv
from flask import Flask, request, jsonify, session
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

CORS(app, supports_credentials=True)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# ---------------- Models ----------------
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    projects = db.relationship("Project", back_populates="user", cascade="all, delete-orphan")
    tasks = db.relationship("Task", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password: str):
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters")
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password or "")

    def to_dict(self):
        return {"id": self.id, "username": self.username, "email": self.email}


class Project(db.Model):
    __tablename__ = "projects"
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("User", back_populates="projects")

    tasks = db.relationship("Task", back_populates="project", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user_id": self.user_id,
        }


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(120), nullable=False)
    deadline = db.Column(db.Date, nullable=True)
    importance_level = db.Column(db.Integer, default=3)  # 1-5
    smart_priority_score = db.Column(db.Integer, default=0)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("User", back_populates="tasks")

    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=True)
    project = db.relationship("Project", back_populates="tasks")

    def compute_priority(self):
        urgency_score = 0
        if self.deadline:
            days_remaining = (self.deadline - date.today()).days
            urgency_score = max(0, 10 - days_remaining)
        self.smart_priority_score = int(urgency_score + (int(self.importance_level) * 2))

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "importance_level": self.importance_level,
            "smart_priority_score": self.smart_priority_score,
            "completed": self.completed,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user_id": self.user_id,
            "project_id": self.project_id,
        }


# ---------------- Helpers ----------------
def require_auth():
    uid = session.get("user_id")
    if not uid:
        return None, (jsonify({"error": "Not authenticated"}), 401)
    return uid, None


@app.get("/")
def home():
    return {"message": "Smart Task Manager backend running"}


@app.get("/api")
def api_home():
    return {"message": "API OK"}


# ---------------- Auth ----------------
@app.post("/api/signup")
def signup():
    data = request.get_json() or {}
    try:
        user = User(username=(data.get("username") or "").strip(), email=(data.get("email") or "").strip())
        user.set_password(data.get("password"))
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        return jsonify(user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.post("/api/login")
def login():
    data = request.get_json() or {}
    user = User.query.filter_by(email=(data.get("email") or "").strip()).first()
    if not user or not user.check_password(data.get("password")):
        return jsonify({"error": "Invalid email or password"}), 401
    session["user_id"] = user.id
    return jsonify(user.to_dict()), 200


@app.get("/api/me")
def me():
    uid, err = require_auth()
    if err:
        return err
    user = User.query.get(uid)
    return jsonify(user.to_dict()), 200


@app.delete("/api/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200


# ---------------- Projects CRUD ----------------
@app.get("/api/projects")
def list_projects():
    uid, err = require_auth()
    if err:
        return err
    projects = Project.query.filter_by(user_id=uid).order_by(Project.created_at.desc()).all()
    return jsonify([p.to_dict() for p in projects]), 200


@app.post("/api/projects")
def create_project():
    uid, err = require_auth()
    if err:
        return err
    data = request.get_json() or {}
    try:
        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("Project name is required")
        p = Project(name=name, user_id=uid)
        db.session.add(p)
        db.session.commit()
        return jsonify(p.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.patch("/api/projects/<int:project_id>")
def update_project(project_id):
    uid, err = require_auth()
    if err:
        return err
    p = Project.query.filter_by(id=project_id, user_id=uid).first()
    if not p:
        return jsonify({"error": "Project not found"}), 404
    data = request.get_json() or {}
    try:
        if "name" in data:
            name = (data.get("name") or "").strip()
            if not name:
                raise ValueError("Project name is required")
            p.name = name
        db.session.commit()
        return jsonify(p.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.delete("/api/projects/<int:project_id>")
def delete_project(project_id):
    uid, err = require_auth()
    if err:
        return err
    p = Project.query.filter_by(id=project_id, user_id=uid).first()
    if not p:
        return jsonify({"error": "Project not found"}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200


# ---------------- Tasks CRUD + Pagination ----------------
@app.get("/api/tasks")
def list_tasks():
    uid, err = require_auth()
    if err:
        return err

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    per_page = max(1, min(per_page, 50))

    q = Task.query.filter_by(user_id=uid).order_by(Task.completed.asc(), Task.smart_priority_score.desc())
    pagination = q.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "items": [t.to_dict() for t in pagination.items],
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,
    }), 200


@app.post("/api/tasks")
def create_task():
    uid, err = require_auth()
    if err:
        return err

    data = request.get_json() or {}
    try:
        title = (data.get("title") or "").strip()
        if not title:
            raise ValueError("Task title is required")

        deadline = data.get("deadline")
        deadline = date.fromisoformat(deadline) if deadline else None

        importance_level = int(data.get("importance_level", 3))
        if importance_level < 1 or importance_level > 5:
            raise ValueError("importance_level must be between 1 and 5")

        project_id = data.get("project_id")
        if project_id is not None:
            p = Project.query.filter_by(id=project_id, user_id=uid).first()
            if not p:
                raise ValueError("Invalid project_id")

        t = Task(
            title=title,
            deadline=deadline,
            importance_level=importance_level,
            completed=bool(data.get("completed", False)),
            user_id=uid,
            project_id=project_id,
        )
        t.compute_priority()
        db.session.add(t)
        db.session.commit()
        return jsonify(t.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.patch("/api/tasks/<int:task_id>")
def update_task(task_id):
    uid, err = require_auth()
    if err:
        return err

    t = Task.query.filter_by(id=task_id, user_id=uid).first()
    if not t:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json() or {}
    try:
        if "title" in data:
            title = (data.get("title") or "").strip()
            if not title:
                raise ValueError("Task title is required")
            t.title = title

        if "deadline" in data:
            t.deadline = date.fromisoformat(data["deadline"]) if data["deadline"] else None

        if "importance_level" in data:
            importance_level = int(data["importance_level"])
            if importance_level < 1 or importance_level > 5:
                raise ValueError("importance_level must be between 1 and 5")
            t.importance_level = importance_level

        if "completed" in data:
            t.completed = bool(data["completed"])

        if "project_id" in data:
            project_id = data["project_id"]
            if project_id is None:
                t.project_id = None
            else:
                p = Project.query.filter_by(id=project_id, user_id=uid).first()
                if not p:
                    raise ValueError("Invalid project_id")
                t.project_id = project_id

        t.compute_priority()
        db.session.commit()
        return jsonify(t.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    uid, err = require_auth()
    if err:
        return err

    t = Task.query.filter_by(id=task_id, user_id=uid).first()
    if not t:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(t)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
