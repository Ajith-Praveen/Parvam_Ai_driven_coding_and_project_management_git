from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from ..models import Student

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    return render_template('dashboard.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    # lightweight stats for dashboard; heavy logic can be moved to API endpoints
    total_students = Student.query.count()
    avg_marks = None
    students = Student.query.all()
    if students:
        total = sum([s.total_marks or 0 for s in students])
        avg_marks = round(total / len(students), 2)

    return render_template('dashboard.html', total_students=total_students, avg_marks=avg_marks)


@main_bp.route('/api/stats')
@login_required
def api_stats():
    # returns JSON data for charts (counts per classroom and average marks)
    students = Student.query.all()
    class_counts = {}
    class_marks = {}

    for s in students:
        cls = s.classroom or 'Unassigned'
        class_counts[cls] = class_counts.get(cls, 0) + 1
        class_marks.setdefault(cls, []).append(s.total_marks or 0)

    avg_by_class = {k: round(sum(v)/len(v), 2) if v else 0 for k, v in class_marks.items()}

    return jsonify({
        'counts': class_counts,
        'averages': avg_by_class
    })
