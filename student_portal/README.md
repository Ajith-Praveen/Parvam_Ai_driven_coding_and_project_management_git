Student Portal — Flask app

Overview

This project is a starter full-stack Flask application with:
- Authentication (register / login / logout)
- Student management (CRUD)
- Report exports (CSV / Excel / PDF)
- Dashboard with charts
- Configurable database: MySQL (XAMPP) or SQLite fallback for quick runs
- Dark themed UI inspired by Batman / Ironman (theme toggle)

Quick start (SQLite fallback)

1. Create a virtualenv and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r student_portal/requirements.txt
```

3. Run the app (uses SQLite by default):

```powershell
python student_portal/run.py
```

Open http://127.0.0.1:5000

Using MySQL (XAMPP)

1. Install and start XAMPP. Start Apache and MySQL from the XAMPP Control Panel.
2. Open phpMyAdmin at http://localhost/phpmyadmin and create a database named `student_portal_db` (or a name you prefer).
3. Set the `DATABASE_URL` environment variable to point to your MySQL database. Example (PowerShell):

```powershell
$env:DATABASE_URL = "mysql+pymysql://root:YOUR_PASSWORD@localhost/student_portal_db"
$env:USE_SQLITE = "0"
```

4. Install requirements and run the app as above.

Notes

- Reporting dependencies (pandas, openpyxl, reportlab) are listed in `requirements.txt`. The app lazily imports heavy packages when exporting reports so the server can start even if you haven't installed optional packages yet.
- For production use configure a secure `SECRET_KEY`, use a proper WSGI server, and secure the database credentials.

Files of interest

- `student_portal/app` — application package (blueprints, models, config)
- `student_portal/templates` — Jinja2 templates
- `student_portal/static` — CSS & JS (theme + charts)
- `student_portal/run.py` — run the app

