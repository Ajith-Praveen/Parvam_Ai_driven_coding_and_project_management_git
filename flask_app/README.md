# Iron Man Neon Student Portal 🚀

A modern, interactive student management system with a stunning **Iron Man-themed neon UI** built with Flask and MySQL. Features complete authentication, student management, and dashboard analytics.

## 🌟 Features

- **Advanced Authentication**: Secure login/logout with session management
- **Database Integration**: MySQL with XAMPP for persistent data storage
- **User Roles**: Admin and Student roles with different access levels
- **Student Management**: Complete CRUD operations for student records
- **Iron Man Neon Theme**: Dark mode with vibrant neon colors (red, gold, orange)
- **Interactive UI**: Smooth animations, hover effects, and responsive design
- **Admin Dashboard**: Real-time statistics and student overview
- **Student Dashboard**: Personalized academic information
- **Profile Management**: Update personal and academic details

## 📋 Prerequisites

- Python 3.8+
- MySQL Server (via XAMPP)
- pip package manager

## 🛠️ Installation & Setup

### 1. Install XAMPP
Download and install XAMPP from [Apache Friends](https://www.apachefriends.org/)

### 2. Start MySQL in XAMPP
- Open XAMPP Control Panel
- Click "Start" for Apache (if needed)
- Click "Start" for MySQL

### 3. Create Database
Open phpMyAdmin (http://localhost/phpmyadmin) and create a new database:
```sql
CREATE DATABASE student_portal;
```

### 4. Clone/Extract Project
Extract the project to your desired location.

### 5. Install Python Dependencies
Navigate to the flask_app directory and install requirements:
```bash
cd flask_app
pip install -r requirements.txt
```

### 6. Configure Database Connection
Open `config.py` and verify the MySQL settings:
```python
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = ''  # XAMPP default
MYSQL_DB = 'student_portal'
```

### 7. Initialize Database
Run the application once to create tables automatically:
```bash
python run.py
```

### 8. Create Admin User (Optional)
Access the application and register an admin account through the interface.

## 🚀 Running the Application

### Start the Flask Application
```bash
python run.py
```

The application will be available at: `http://localhost:5000`

## 👤 Demo Credentials

### Admin Account
- **Username**: admin
- **Password**: admin123

### Student Account
- **Username**: student
- **Password**: student123

## 📁 Project Structure

```
flask_app/
├── run.py                    # Application entry point
├── config.py                 # Configuration settings
├── models.py                 # Database models (User, Student)
├── auth_routes.py            # Authentication routes
├── student_routes.py         # Student management routes
├── requirements.txt          # Python dependencies
├── static/
│   └── css/
│       └── style.css        # Iron Man neon theme CSS
└── templates/
    ├── base.html
    ├── home.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── student_dashboard.html
    └── ... more templates
```

## 🎨 Iron Man Neon Theme

- **Primary Color**: Red-Orange (#ff3d00)
- **Accent Color**: Gold (#ffd700)
- **Dark Background**: Deep Navy (#0a0e27)
- **Interactive Elements**: Smooth animations and hover effects

## 🔒 Security Features

- Password hashing using Werkzeug
- Session management
- Role-based access control
- Input validation

## 📞 Support

For issues or questions, open an issue in the repository.

---

**Start XAMPP MySQL before running the application!** ⚡

To get started quickly:
```bash
pip install -r requirements.txt
python run.py
```