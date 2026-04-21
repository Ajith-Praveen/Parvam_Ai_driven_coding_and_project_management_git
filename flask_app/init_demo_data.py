"""
Database Initialization Script
Initialize the database with demo data for testing
"""

from run import create_app, db
from models import User, Student
from datetime import datetime, timedelta
import random

def create_demo_data():
    """Create demo users and students for testing"""
    
    app = create_app()
    
    with app.app_context():
        # Check if data already exists
        if User.query.filter_by(username='admin').first():
            print("❌ Demo data already exists!")
            return
        
        print("🚀 Creating demo data...")
        
        # Create admin user
        admin = User(
            username='admin',
            email='admin@ironman.com',
            role='admin',
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.flush()
        print("✅ Admin user created (admin/admin123)")
        
        # Create staff user
        staff = User(
            username='staff',
            email='staff@ironman.com',
            role='staff',
            is_active=True
        )
        staff.set_password('staff123')
        db.session.add(staff)
        db.session.flush()
        print("✅ Staff user created (staff/staff123)")
        
        # Create demo students
        departments = ['CSE', 'ECE', 'ME', 'CE', 'EE']
        student_data = [
            ('student', 'student@ironman.com', 'Stark', 'Tony', 'CSE'),
            ('captain', 'captain@ironman.com', 'Rogers', 'Steve', 'ECE'),
            ('hulk', 'hulk@ironman.com', 'Banner', 'Bruce', 'ME'),
            ('widow', 'widow@ironman.com', 'Romanoff', 'Natasha', 'CE'),
            ('hawk', 'hawk@ironman.com', 'Barton', 'Clint', 'EE'),
        ]
        
        for i, (username, email, lastname, firstname, dept) in enumerate(student_data, 1):
            # Create user
            user = User(
                username=username,
                email=email,
                role='student',
                is_active=True
            )
            user.set_password('student123')
            db.session.add(user)
            db.session.flush()
            
            # Create student profile
            student = Student(
                user_id=user.id,
                roll_number=f"STU{1000 + user.id}",
                first_name=firstname,
                last_name=lastname,
                department=dept,
                semester=random.randint(1, 8),
                phone=f"+91 98765{4321 + i:04d}",
                address=f"{i} Super Hero Lane, Stark Tower",
                city='New York',
                state='NY',
                country='USA',
                postal_code='10001',
                gpa=round(random.uniform(3.0, 4.0), 2),
                enrollment_date=datetime.utcnow() - timedelta(days=random.randint(100, 500)),
                status='active'
            )
            db.session.add(student)
            print(f"✅ Student created: {firstname} {lastname} ({username}/student123)")
        
        # Commit all changes
        db.session.commit()
        
        print("\n" + "="*50)
        print("✅ Demo data initialized successfully!")
        print("="*50)
        print("\n📋 Test Accounts Created:\n")
        print("ADMIN:")
        print("  Username: admin")
        print("  Password: admin123")
        print("  Role: Administrator\n")
        print("STAFF:")
        print("  Username: staff")
        print("  Password: staff123")
        print("  Role: Staff (can manage students)\n")
        print("STUDENTS:")
        for username, _, _, _ , _ in student_data:
            print(f"  Username: {username}")
        print("  Password: student123 (all)")
        print("  Role: Student\n")
        print("="*50)


if __name__ == '__main__':
    print("\n⚡ Iron Man Student Portal - Database Initialization\n")
    
    try:
        create_demo_data()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\n💡 Make sure:")
        print("  1. MySQL is running in XAMPP")
        print("  2. student_portal database exists")
        print("  3. The Flask app has been run once to create tables")
