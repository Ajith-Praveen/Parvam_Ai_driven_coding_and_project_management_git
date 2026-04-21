import os
from flask import Flask, redirect, url_for, session
from routes.auth import auth_bp
from routes.recipes import recipes_bp
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "super-secret-nalas-recipe-key")

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(recipes_bp, url_prefix='/recipes')

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('recipes.dashboard'))
    return redirect(url_for('auth.login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
