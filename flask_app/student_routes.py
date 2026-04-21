from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Student, User
from datetime import datetime

student_bp = Blueprint('student', __name__, url_prefix='/students')

@student_bp.route('/')
@login_required
def index():
    """List all students (Admin and Staff)"""
    if current_user.role not in ['admin', 'staff']:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    
    query = Student.query
    
    if search:
        query = query.filter(
            (Student.first_name.ilike(f'%{search}%')) |
            (Student.last_name.ilike(f'%{search}%')) |
            (Student.roll_number.ilike(f'%{search}%')) |
            (Student.department.ilike(f'%{search}%'))
        )
    
    students = query.paginate(page=page, per_page=10)
    return render_template('students_list.html', students=students, search=search)


@student_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create new student (Admin and Staff)"""
    if current_user.role not in ['admin', 'staff']:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            # Create new user
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            
            if not username or not email or not password:
                flash('Username, email, and password are required!', 'danger')
                return redirect(url_for('student.create'))
            
            if User.query.filter_by(username=username).first():
                flash('Username already exists!', 'warning')
                return redirect(url_for('student.create'))
            
            if User.query.filter_by(email=email).first():
                flash('Email already exists!', 'warning')
                return redirect(url_for('student.create'))
            
            user = User(username=username, email=email, role='student')
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            
            # Create student profile
            roll_number = request.form.get('roll_number', f'STU{user.id:04d}')
            student = Student(
                user_id=user.id,
                roll_number=roll_number,
                first_name=request.form.get('first_name', ''),
                last_name=request.form.get('last_name', ''),
                department=request.form.get('department', 'Unassigned'),
                semester=int(request.form.get('semester', 1)),
                phone=request.form.get('phone', ''),
                address=request.form.get('address', ''),
                city=request.form.get('city', ''),
                state=request.form.get('state', ''),
                country=request.form.get('country', ''),
                postal_code=request.form.get('postal_code', ''),
                enrollment_date=datetime.utcnow()
            )
            db.session.add(student)
            db.session.commit()
            
            flash('Student created successfully!', 'success')
            return redirect(url_for('student.index'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating student: {str(e)}', 'danger')
            return redirect(url_for('student.create'))
    
    return render_template('student_create.html')


@student_bp.route('/<int:student_id>')
@login_required
def view(student_id):
    """View student details"""
    student = Student.query.get_or_404(student_id)
    
    # Check if user has permission to view
    if current_user.role not in ['admin', 'staff'] and current_user.id != student.user_id:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    return render_template('student_view.html', student=student)


@student_bp.route('/<int:student_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(student_id):
    """Edit student details"""
    student = Student.query.get_or_404(student_id)
    
    # Check if user has permission to edit
    if current_user.role not in ['admin', 'staff'] and current_user.id != student.user_id:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            student.first_name = request.form.get('first_name', student.first_name)
            student.last_name = request.form.get('last_name', student.last_name)
            student.phone = request.form.get('phone', '')
            student.address = request.form.get('address', '')
            student.city = request.form.get('city', '')
            student.state = request.form.get('state', '')
            student.country = request.form.get('country', '')
            student.postal_code = request.form.get('postal_code', '')
            student.department = request.form.get('department', student.department)
            student.semester = int(request.form.get('semester', student.semester))
            student.gpa = float(request.form.get('gpa', student.gpa))
            student.status = request.form.get('status', student.status)
            
            db.session.commit()
            flash('Student updated successfully!', 'success')
            return redirect(url_for('student.view', student_id=student.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating student: {str(e)}', 'danger')
            return redirect(url_for('student.edit', student_id=student.id))
    
    return render_template('student_edit.html', student=student)


@student_bp.route('/<int:student_id>/delete', methods=['POST'])
@login_required
def delete(student_id):
    """Delete student"""
    if current_user.role not in ['admin', 'staff']:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    student = Student.query.get_or_404(student_id)
    
    try:
        user_id = student.user_id
        db.session.delete(student)
        
        # Also delete the associated user
        user = User.query.get(user_id)
        if user:
            db.session.delete(user)
        
        db.session.commit()
        flash('Student deleted successfully!', 'success')
        return redirect(url_for('student.index'))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting student: {str(e)}', 'danger')
        return redirect(url_for('student.view', student_id=student.id))


@student_bp.route('/api/stats')
@login_required
def get_stats():
    """Get student statistics (Admin and Staff)"""
    if current_user.role not in ['admin', 'staff']:
        return {'error': 'Access denied'}, 403
    
    try:
        total_students = Student.query.count()
        active_students = Student.query.filter_by(status='active').count()
        departments = db.session.query(Student.department, db.func.count()).group_by(Student.department).all()
        
        department_stats = [{'department': dept, 'count': count} for dept, count in departments]
        
        return jsonify({
            'total_students': total_students,
            'active_students': active_students,
            'inactive_students': total_students - active_students,
            'departments': department_stats
        })
    
    except Exception as e:
        return {'error': str(e)}, 500
