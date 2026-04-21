# Iron Man Student Portal - Setup Guide

## Quick Start (5 Minutes)

### Step 1: Start XAMPP
1. Open XAMPP Control Panel
2. Click **Start** button next to MySQL
3. Wait for MySQL to show as "Running" (green)

### Step 2: Create Database
1. Open browser and go to: http://localhost/phpmyadmin
2. Click **New** in the left sidebar
3. Database name: `student_portal`
4. Collation: `utf8mb4_unicode_ci`
5. Click **Create**

### Step 3: Install & Run Flask App
```bash
cd flask_app
pip install -r requirements.txt
python run.py
```

The app will open at: **http://localhost:5000**

### Step 4: Login
Use these credentials:
- **Username**: admin
- **Password**: admin123

---

## Detailed Configuration

### MySQL Connection Issue?

If you get: `Access denied for user 'root'@'localhost'`

**Solution**: 
1. XAMPP default has no password for 'root' user
2. Make sure MySQL is running (green in XAMPP)
3. Verify `config.py` has:
   ```python
   MYSQL_USER = 'root'
   MYSQL_PASSWORD = ''  # Empty
   ```

### Change Port

If port 5000 is in use, edit `run.py`:
```python
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='localhost', port=5001)  # Change 5000 to 5001
```

---

## Database Schema

The app automatically creates these tables:
- `users` - User accounts with authentication
- `students` - Student profiles with academic info

---

## Features Guide

### For Admin
- Dashboard with statistics
- Add/Edit/Delete students
- View all students with search
- Student analytics

### For Student
- View personal dashboard
- View academic information
- Edit profile details
- Update contact information

---

## Troubleshooting

| Error | Solution |
|-------|----------|
| `No module named 'flask'` | Run: `pip install -r requirements.txt` |
| `Cannot connect to MySQL` | Start MySQL in XAMPP |
| `Address already in use` | Change port in `run.py` |
| `Tables not created` | Delete `student_portal` DB and restart app |
| `Login fails` | Register a new account first |

---

## Default System Settings

- **Debug Mode**: Enabled (auto-reload on code change)
- **Session Timeout**: 30 minutes
- **Max Upload Size**: 16MB
- **Database**: MySQL (via XAMPP)

---

## Next Steps

1. ✅ Start MySQL in XAMPP
2. ✅ Create `student_portal` database
3. ✅ Install Python packages
4. ✅ Run the Flask app
5. ✅ Login and explore!

---

**Need Help?** Check the README.md for detailed documentation.
