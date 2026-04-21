from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Student
from datetime import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User Registration"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        role = request.form.get('role', 'student')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('auth.register'))
        
        if password != password_confirm:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('auth.register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters!', 'danger')
            return redirect(url_for('auth.register'))
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'warning')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists!', 'warning')
            return redirect(url_for('auth.register'))
        
        try:
            # Create new user
            user = User(username=username, email=email, role=role)
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            
            # If student role, create student profile
            if role == 'student':
                student = Student(
                    user_id=user.id,
                    roll_number=f"STU{user.id:04d}",
                    first_name=username,
                    last_name='',
                    department='Unassigned',
                    enrollment_date=datetime.utcnow()
                )
                db.session.add(student)
            
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error during registration: {str(e)}', 'danger')
            return redirect(url_for('auth.register'))
    
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User Login"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not username or not password:
            flash('Username and password are required!', 'danger')
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated!', 'warning')
                return redirect(url_for('auth.login'))
            
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.username}!', 'success')
            
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('index'))
        
        else:
            flash('Invalid username or password!', 'danger')
            return redirect(url_for('auth.login'))
    
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User Logout"""
    logout_user()
    flash('You have been logged out successfully!', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/profile')
@login_required
def profile():
    """User Profile"""
    student = None
    if current_user.role == 'student':
        student = Student.query.filter_by(user_id=current_user.id).first()
    
    return render_template('profile.html', user=current_user, student=student)


@auth_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit User Profile"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        
        if not email:
            flash('Email is required!', 'danger')
            return redirect(url_for('auth.edit_profile'))
        
        # Check if email is already taken
        existing_user = User.query.filter_by(email=email).first()
        if existing_user and existing_user.id != current_user.id:
            flash('Email already exists!', 'warning')
            return redirect(url_for('auth.edit_profile'))
        
        try:
            current_user.email = email
            
            # Update student details if available
            if current_user.role == 'student':
                student = Student.query.filter_by(user_id=current_user.id).first()
                if student:
                    student.first_name = request.form.get('first_name', student.first_name)
                    student.last_name = request.form.get('last_name', student.last_name)
                    student.phone = request.form.get('phone', '')
                    student.address = request.form.get('address', '')
                    student.city = request.form.get('city', '')
                    student.state = request.form.get('state', '')
                    student.country = request.form.get('country', '')
                    student.postal_code = request.form.get('postal_code', '')
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('auth.profile'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
            return redirect(url_for('auth.edit_profile'))
    
    student = None
    if current_user.role == 'student':
        student = Student.query.filter_by(user_id=current_user.id).first()
    
    return render_template('edit_profile.html', user=current_user, student=student)
