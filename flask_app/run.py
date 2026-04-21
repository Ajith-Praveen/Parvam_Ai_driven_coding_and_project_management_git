from flask import Flask, render_template, redirect, url_for, session
from flask_login import login_required, current_user, logout_user
from config import Config
from models import db, login_manager, User, Student
import os
from datetime import datetime

def create_app(config_class=Config):
    """Application Factory"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message_category = 'info'
    login_manager.login_message = 'Please log in to access this page.'
    
    with app.app_context():
        # Create database tables
        db.create_all()
    
    # Register blueprints
    from auth_routes import auth_bp
    from student_routes import student_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    
    # Context processors
    @app.context_processor
    def inject_user():
        return {'current_user': current_user}
    
    # Routes
    @app.route('/')
    def index():
        """Home page"""
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                total_students = Student.query.count()
                total_users = User.query.count()
                return render_template('dashboard.html', 
                                     total_students=total_students,
                                     total_users=total_users)
            else:
                student = Student.query.filter_by(user_id=current_user.id).first()
                return render_template('student_dashboard.html', student=student)
        return render_template('home.html')
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        """Dashboard"""
        if current_user.role == 'admin':
            total_students = Student.query.count()
            total_users = User.query.count()
            return render_template('dashboard.html', 
                                 total_students=total_students,
                                 total_users=total_users)
        else:
            student = Student.query.filter_by(user_id=current_user.id).first()
            return render_template('student_dashboard.html', student=student)
    
    @app.errorhandler(404)
    def page_not_found(e):
        """404 Error Handler"""
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        """500 Error Handler"""
        db.session.rollback()
        return render_template('500.html'), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='localhost', port=5001)
