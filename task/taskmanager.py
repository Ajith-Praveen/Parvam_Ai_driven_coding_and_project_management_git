# app.py
# COMPLETE Flask Web App
# CRUD + Login + Logout + MySQL (XAMPP phpMyAdmin)
#
# Install:
# pip install flask flask_sqlalchemy flask_login pymysql werkzeug
#
# XAMPP:
# Start Apache + MySQL
# Create DB in phpMyAdmin:
# flask_auth_db
#
# Run:
# python app.py
#
# Open:
# http://127.0.0.1:5000

from flask import Flask, request, redirect, url_for, render_template_string, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# -------------------------------------------------------
# FLASK CONFIG
# -------------------------------------------------------
app = Flask(__name__)
app.secret_key = "maxprosecret"

# Use SQLite for easier setup (no MySQL needed)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# -------------------------------------------------------
# LOGIN MANAGER
# -------------------------------------------------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# -------------------------------------------------------
# MODELS
# -------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(300))

class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

# -------------------------------------------------------
# CREATE TABLES
# -------------------------------------------------------
with app.app_context():
    db.create_all()

# -------------------------------------------------------
# USER LOADER
# -------------------------------------------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -------------------------------------------------------
# BASE STYLE
# -------------------------------------------------------
STYLE = """
<style>
body{
    margin:0;
    font-family:Arial;
    background:#0f172a;
    color:white;
}
.container{
    width:90%;
    margin:auto;
    margin-top:30px;
}
.card{
    background:#1e293b;
    padding:25px;
    border-radius:15px;
    margin-bottom:20px;
}
input,textarea{
    width:100%;
    padding:12px;
    margin-top:10px;
    margin-bottom:12px;
    border:none;
    border-radius:10px;
    background:#334155;
    color:white;
}
button{
    background:#2563eb;
    color:white;
    border:none;
    padding:12px 20px;
    border-radius:10px;
    cursor:pointer;
}
button:hover{
    background:#1d4ed8;
}
a{
    color:#60a5fa;
    text-decoration:none;
}
table{
    width:100%;
    border-collapse:collapse;
}
th,td{
    padding:12px;
    border-bottom:1px solid #334155;
}
.flash{
    background:#16a34a;
    padding:10px;
    border-radius:10px;
    margin-bottom:15px;
}
.top{
    display:flex;
    justify-content:space-between;
    align-items:center;
}
</style>
"""

# -------------------------------------------------------
# REGISTER
# -------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        existing = User.query.filter_by(username=username).first()

        if existing:
            flash("Username already exists")
            return redirect("/register")

        hashed = generate_password_hash(password)

        user = User(
            username=username,
            password=hashed
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Login now.")
        return redirect("/login")

    return render_template_string(f"""
    {STYLE}

    <div class="container">
    <div class="card">

    <h2>📝 Register</h2>

    {{% with messages = get_flashed_messages() %}}
    {{% for msg in messages %}}
    <div class="flash">{{{{ msg }}}}</div>
    {{% endfor %}}
    {{% endwith %}}

    <form method="POST">

    <input type="text" name="username" placeholder="Username" required>
    <input type="password" name="password" placeholder="Password" required>

    <button type="submit">Register</button>

    </form>

    <br>
    <a href="/login">Already have account? Login</a>

    </div>
    </div>
    """)

# -------------------------------------------------------
# LOGIN
# -------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful")
            return redirect("/dashboard")

        flash("Invalid credentials")

    return render_template_string(f"""
    {STYLE}

    <div class="container">
    <div class="card">

    <h2>🔐 Login</h2>

    {{% with messages = get_flashed_messages() %}}
    {{% for msg in messages %}}
    <div class="flash">{{{{ msg }}}}</div>
    {{% endfor %}}
    {{% endwith %}}

    <form method="POST">

    <input type="text" name="username" placeholder="Username" required>
    <input type="password" name="password" placeholder="Password" required>

    <button type="submit">Login</button>

    </form>

    <br>
    <a href="/register">Create Account</a>

    </div>
    </div>
    """)

# -------------------------------------------------------
# LOGOUT
# -------------------------------------------------------
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out")
    return redirect("/login")

# -------------------------------------------------------
# DASHBOARD + READ
# -------------------------------------------------------
@app.route("/")
@app.route("/dashboard")
@login_required
def dashboard():

    tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.id.desc()).all()

    return render_template_string(f"""
    {STYLE}

    <div class="container">

    <div class="card">

    <div class="top">
        <h2>⚡ Welcome {{{{ current_user.username }}}}</h2>
        <a href="/logout">🚪 Logout</a>
    </div>

    </div>

    <div class="card">

    <h3>➕ Add Task</h3>

    <form method="POST" action="/add">

    <input type="text" name="title" placeholder="Task Title" required>
    <textarea name="description" placeholder="Task Description"></textarea>

    <button type="submit">Add Task</button>

    </form>

    </div>

    <div class="card">

    <h3>📋 Your Tasks</h3>

    <table>
    <tr>
        <th>ID</th>
        <th>Title</th>
        <th>Description</th>
        <th>Actions</th>
    </tr>

    {{% for task in tasks %}}
    <tr>
        <td>{{{{ task.id }}}}</td>
        <td>{{{{ task.title }}}}</td>
        <td>{{{{ task.description }}}}</td>
        <td>
            <a href="/edit/{{{{ task.id }}}}">✏ Edit</a> |
            <a href="/delete/{{{{ task.id }}}}">🗑 Delete</a>
        </td>
    </tr>
    {{% endfor %}}

    </table>

    </div>

    </div>
    """, tasks=tasks)

# -------------------------------------------------------
# CREATE
# -------------------------------------------------------
@app.route("/add", methods=["POST"])
@login_required
def add():

    task = Task(
        title=request.form["title"],
        description=request.form["description"],
        user_id=current_user.id
    )

    db.session.add(task)
    db.session.commit()

    flash("Task added")
    return redirect("/dashboard")

# -------------------------------------------------------
# UPDATE
# -------------------------------------------------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit(id):

    task = Task.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":

        task.title = request.form["title"]
        task.description = request.form["description"]

        db.session.commit()

        flash("Task updated")
        return redirect("/dashboard")

    return render_template_string(f"""
    {STYLE}

    <div class="container">
    <div class="card">

    <h2>✏ Edit Task</h2>

    <form method="POST">

    <input type="text" name="title" value="{{{{ task.title }}}}">
    <textarea name="description">{{{{ task.description }}}}</textarea>

    <button type="submit">Update</button>

    </form>

    <br>
    <a href="/dashboard">⬅ Back</a>

    </div>
    </div>
    """, task=task)

# -------------------------------------------------------
# DELETE
# -------------------------------------------------------
@app.route("/delete/<int:id>")
@login_required
def delete(id):

    task = Task.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(task)
    db.session.commit()

    flash("Task deleted")
    return redirect("/dashboard")

# -------------------------------------------------------
# START
# -------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)