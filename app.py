from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, UserMixin, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
import json
from datetime import datetime
import pytz

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///location.db'
db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)

# Route model
class Route(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.String, db.ForeignKey('user.id'))
    name = db.Column(db.String(150), nullable=False)
    data = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=lambda:datetime.now(pytz.timezone('Asia/Kolkata')))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return render_template('frontpage.html', user=current_user)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        user = User(username=username, password_hash=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials", 401
        
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/save_route', methods=['POST'])
@login_required
def save_route():
    route_data = request.json.get('route')
    route_name = request.json.get('name')
    route_id = str(uuid.uuid4())
    new_route = Route(id=route_id, user_id=current_user.id, name=route_name, data=str(route_data))
    db.session.add(new_route)
    db.session.commit()
    return jsonify({"share_url": url_for('view_route', route_id=route_id)})

@app.route('/view_route/<route_id>')
def view_route(route_id):
    route = Route.query.get(route_id)
    if not route:
        return "Route not found", 404
    return render_template('view_route.html', route=route.data)

@app.route('/past_routes')
@login_required
def past_routes():
    user_routes = Route.query.filter_by(user_id=current_user.id).order_by(Route.timestamp.desc()).all()
    return render_template('past_routes.html', routes=user_routes)

@app.before_request
def create_tables():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)