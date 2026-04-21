from flask import Blueprint, send_file, make_response, render_template, request, flash, redirect, url_for
from flask_login import login_required
from io import BytesIO
from ..models import Student

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/')
@login_required
def reports_index():
    return render_template('reports/generate.html')


@reports_bp.route('/export/csv')
@login_required
def export_csv():
    # lazy import so the app can start without heavy packages installed
    import pandas as pd

    students = Student.query.all()
    data = [s.as_dict() for s in students]
    df = pd.DataFrame(data)

    csv = df.to_csv(index=False)
    response = make_response(csv)
    response.headers['Content-Disposition'] = 'attachment; filename=students.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response


@reports_bp.route('/export/excel')
@login_required
def export_excel():
    import pandas as pd
    from io import BytesIO

    students = Student.query.all()
    data = [s.as_dict() for s in students]
    df = pd.DataFrame(data)

    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Students')
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name='students.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@reports_bp.route('/export/pdf')
@login_required
def export_pdf():
    # generate a simple PDF using reportlab (lazy import)
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
    except Exception:
        flash('PDF export requires reportlab. Install optional dependencies.')
        return redirect(url_for('reports.reports_index'))

    students = Student.query.order_by(Student.id.asc()).all()

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    p.setFont('Helvetica', 10)

    x = 50
    y = 750

    p.drawString(x, y, 'Student Report')
    y -= 30

    for s in students:
        line = f"{s.roll_no} - {s.full_name()} - Class: {s.classroom or ''} - Marks: {s.total_marks or ''}"
        p.drawString(x, y, line)
        y -= 16
        if y < 50:
            p.showPage()
            p.setFont('Helvetica', 10)
            y = 750

    p.save()
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name='students.pdf', mimetype='application/pdf')
