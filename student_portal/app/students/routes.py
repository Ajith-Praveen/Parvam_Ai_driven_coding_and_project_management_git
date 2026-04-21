from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from ..extensions import db
from ..models import Student

students_bp = Blueprint('students', __name__)


@students_bp.route('/')
@login_required
def list_students():
    students = Student.query.order_by(Student.id.desc()).all()
    return render_template('students/list.html', students=students)


@students_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        roll_no = request.form.get('roll_no')
        classroom = request.form.get('classroom')
        total_marks = request.form.get('total_marks')

        if not first_name or not last_name or not roll_no:
            flash('First name, last name and roll number are required')
            return redirect(url_for('students.add_student'))

        existing = Student.query.filter_by(roll_no=roll_no).first()
        if existing:
            flash('A student with that roll number already exists')
            return redirect(url_for('students.add_student'))

        student = Student(
            first_name=first_name,
            last_name=last_name,
            roll_no=roll_no,
            classroom=classroom,
            total_marks=int(total_marks) if total_marks else None
        )

        db.session.add(student)
        db.session.commit()

        flash('Student added')
        return redirect(url_for('students.list_students'))

    return render_template('students/form.html', action='Add')


@students_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_student(id):
    student = Student.query.get_or_404(id)

    if request.method == 'POST':
        student.first_name = request.form.get('first_name')
        student.last_name = request.form.get('last_name')
        student.roll_no = request.form.get('roll_no')
        student.classroom = request.form.get('classroom')
        total_marks = request.form.get('total_marks')
        student.total_marks = int(total_marks) if total_marks else None

        db.session.commit()
        flash('Student updated')
        return redirect(url_for('students.list_students'))

    return render_template('students/form.html', action='Edit', student=student)


@students_bp.route('/delete/<int:id>')
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted')
    return redirect(url_for('students.list_students'))
