import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

# Initialize Flask app
app = Flask(__name__)

# Security configuration
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    app.logger.warning('WARNING: No SECRET_KEY set in environment. Using insecure default key.')
    SECRET_KEY = 'dev_key_for_prototype'

app.config['SECRET_KEY'] = SECRET_KEY
app.config['DATABASE'] = os.path.join(app.root_path, 'careercraft.db')

# Secure session configuration
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# Enable the following in production with HTTPS
# app.config['SESSION_COOKIE_SECURE'] = True

# CSRF Protection
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)

# Rate limiting
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

import json
import os

# Load career database from JSON file
def load_careers():
    careers_file = os.path.join(os.path.dirname(__file__), 'data', 'careers.json')
    try:
        with open(careers_file, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        app.logger.error(f"Error loading careers data: {e}")
        # Fallback to empty dictionary if file not found or invalid
        return {}

# Initialize careers data
CAREERS = load_careers()

# Learning recommendations for skills
LEARNING_RECOMMENDATIONS = {
    'python': ['Codecademy Python Course', 'Python for Everybody (Coursera)', 'Automate the Boring Stuff with Python (Book)'],
    'statistics': ['Khan Academy Statistics', 'Statistics with R (Coursera)', 'Think Stats (Book)'],
    'machine learning': ['Machine Learning by Andrew Ng (Coursera)', 'Fast.ai Practical Deep Learning', 'Hands-On Machine Learning with Scikit-Learn (Book)'],
    'data visualization': ['Data Visualization with Python (Coursera)', 'Tableau Training', 'D3.js Tutorials'],
    'sql': ['SQL for Data Science (Coursera)', 'W3Schools SQL Tutorial', 'SQL Cookbook (Book)'],
    'html': ['MDN Web Docs HTML Guide', 'Codecademy HTML Course', 'HTML & CSS: Design and Build Websites (Book)'],
    'css': ['CSS-Tricks', 'Flexbox Froggy', 'CSS: The Definitive Guide (Book)'],
    'javascript': ['JavaScript.info', 'Eloquent JavaScript (Book)', 'JavaScript30 by Wes Bos'],
    'react': ['React Documentation', 'React - The Complete Guide (Udemy)', 'React for Beginners by Wes Bos'],
    'java': ['Java Programming and Software Engineering Fundamentals (Coursera)', 'Effective Java (Book)', 'Java Brains YouTube Channel'],
    'node.js': ['Node.js Documentation', 'The Complete Node.js Developer Course (Udemy)', 'Node.js Design Patterns (Book)'],
    'databases': ['Database Design (Coursera)', 'MongoDB University', 'Seven Databases in Seven Weeks (Book)'],
    'deep learning': ['Deep Learning Specialization (Coursera)', 'PyTorch Tutorials', 'Deep Learning with Python (Book)'],
    'user research': ['User Research Fundamentals (LinkedIn Learning)', 'Just Enough Research (Book)', 'Nielsen Norman Group Articles'],
    'wireframing': ['Balsamiq Tutorials', 'Wireframing Academy by UXPin', 'The Guide to Wireframing (eBook)'],
    'structural analysis': ['Structural Analysis Courses (edX)', 'Structural Engineering: Mechanics and Design (MIT OpenCourseWare)', 'Structural Analysis (Book by Hibbeler)'],
    'autocad': ['AutoCAD Essential Training (LinkedIn Learning)', 'AutoCAD YouTube Tutorials by CADIntentions', 'Mastering AutoCAD (Book)'],
}

# Database functions
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    with app.open_resource('schema.sql', mode='r') as f:
        db.executescript(f.read().decode('utf8'))

@app.cli.command('init-db')
def init_db_command():
    """Clear the existing data and create new tables."""
    init_db()
    print('Initialized the database.')

# Create schema.sql content as a string and execute it directly
def create_tables():
    schema_sql = '''
    DROP TABLE IF EXISTS users;
    
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        skills TEXT,
        interests TEXT
    );
    '''
    db = get_db()
    db.executescript(schema_sql)
    db.commit()

# Check if database exists, if not create it
def ensure_db_exists():
    if not os.path.exists(app.config['DATABASE']):
        with app.app_context():
            create_tables()
            print("Database created.")

# Call this function when the app starts
ensure_db_exists()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None

        # Validate username and password
        import re
        if not username:
            error = 'Username is required.'
        elif not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
            error = 'Username must be 3-20 characters long and contain only letters, numbers, and underscores.'
        elif not password:
            error = 'Password is required.'
        elif len(password) < 8:
            error = 'Password must be at least 8 characters long.'
        elif db.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone() is not None:
            error = f"User {username} is already registered."

        if error is None:
            db.execute(
                'INSERT INTO users (username, password, skills, interests) VALUES (?, ?, ?, ?)',
                (username, generate_password_hash(password), '', '')
            )
            db.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))

        flash(error, 'danger')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()

        if user is None:
            error = 'Incorrect username.'
        elif not check_password_hash(user['password'], password):
            error = 'Incorrect password.'

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('You have successfully logged in!', 'success')
            return redirect(url_for('dashboard'))

        flash(error, 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/admin/careers', methods=['GET', 'POST'])
@login_required
def admin_careers():
    # Check if user is admin (for simplicity, we'll use a hardcoded admin user ID)
    # In a production app, you would have a proper role-based system
    if session.get('user_id') != 1:  # Assuming user ID 1 is admin
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    careers_file = os.path.join(os.path.dirname(__file__), 'data', 'careers.json')
    
    if request.method == 'POST':
        try:
            # Get the updated careers JSON from the form
            careers_json = request.form.get('careers_json', '{}')
            careers_data = json.loads(careers_json)
            
            # Validate the structure (basic validation)
            if not isinstance(careers_data, dict):
                raise ValueError("Career data must be a dictionary")
                
            for career, skills in careers_data.items():
                if not isinstance(skills, list):
                    raise ValueError(f"Skills for {career} must be a list")
            
            # Write to the file
            with open(careers_file, 'w') as f:
                json.dump(careers_data, f, indent=4)
            
            # Reload the careers data
            global CAREERS
            CAREERS = load_careers()
            
            flash('Career database updated successfully', 'success')
        except (json.JSONDecodeError, ValueError) as e:
            flash(f'Error updating careers: {str(e)}', 'danger')
        
        return redirect(url_for('admin_careers'))
    
    # For GET requests, display the current careers data
    try:
        with open(careers_file, 'r') as f:
            careers_json = json.dumps(json.load(f), indent=4)
    except (FileNotFoundError, json.JSONDecodeError):
        careers_json = '{}'
    
    return render_template('admin_careers.html', careers_json=careers_json)

@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if request.method == 'POST':
        # Update skills and interests
        skills = request.form['skills'].lower()
        interests = request.form['interests'].lower()
        
        db.execute(
            'UPDATE users SET skills = ?, interests = ? WHERE id = ?',
            (skills, interests, session['user_id'])
        )
        db.commit()
        flash('Your profile has been updated!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('dashboard.html', user=user)

@app.route('/suggestions', methods=['GET', 'POST'])
@login_required
def suggestions():
    from utils import normalize_items, fuzzy_match_skills
    
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    # Get skills from form if POST request, otherwise from database
    if request.method == 'POST':
        skills_input = request.form.get('skills', '')
        # Save the updated skills to database
        db.execute(
            'UPDATE users SET skills = ? WHERE id = ?',
            (skills_input, session['user_id'])
        )
        db.commit()
        user_skills = normalize_items(skills_input)
    else:
        user_skills = normalize_items(user['skills'])
    
    # Calculate matches for each career
    career_matches = []
    for career, required_skills in CAREERS.items():
        # Use fuzzy matching to find matched and missing skills
        matched_skills, missing_skills = fuzzy_match_skills(user_skills, required_skills)
        
        # Calculate match percentage
        if required_skills:
            match_percentage = (len(matched_skills) / len(required_skills)) * 100
        else:
            match_percentage = 0
            
        career_matches.append({
            'name': career,
            'match_percentage': round(match_percentage),
            'matched_skills': matched_skills,
            'missing_skills': missing_skills
        })
    
    # Sort by match percentage (descending)
    career_matches.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    return render_template('suggestions.html', career_matches=career_matches)

@app.route('/gap/<career_name>')
@login_required
def gap_analysis(career_name):
    if career_name not in CAREERS:
        flash('Career not found', 'danger')
        return redirect(url_for('suggestions'))
    
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    # Parse user skills
    user_skills = [skill.strip() for skill in user['skills'].split(',')] if user['skills'] else []
    user_skills = [skill for skill in user_skills if skill]  # Remove empty strings
    
    # Get required skills for the career
    required_skills = CAREERS[career_name]
    
    # Identify matched and missing skills
    matched_skills = [skill for skill in user_skills if skill in required_skills]
    missing_skills = [skill for skill in required_skills if skill not in user_skills]
    
    # Get learning recommendations for missing skills
    recommendations = {}
    for skill in missing_skills:
        if skill in LEARNING_RECOMMENDATIONS:
            recommendations[skill] = LEARNING_RECOMMENDATIONS[skill]
        else:
            recommendations[skill] = [f"Search for {skill} courses on platforms like Coursera, Udemy, or YouTube"]
    
    # Calculate match percentage
    if required_skills:
        match_percentage = (len(matched_skills) / len(required_skills)) * 100
    else:
        match_percentage = 0
    
    return render_template(
        'gap.html', 
        career=career_name,
        match_percentage=round(match_percentage),
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        recommendations=recommendations
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)