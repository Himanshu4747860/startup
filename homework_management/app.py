from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, jsonify
import sqlite3
import os
import hashlib
import secrets
from datetime import datetime
from werkzeug.utils import secure_filename
from functools import wraps
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))

# Configure logging
log_level = getattr(logging, os.environ.get('LOG_LEVEL', 'INFO').upper())
logging.basicConfig(level=log_level)
logger = logging.getLogger(__name__)

# File upload configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Database file
DATABASE = 'homework.db'

# Create uploads directory if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Database setup
def get_db():
    db = sqlite3.connect(DATABASE, timeout=20)  # 20 second timeout for lock waiting
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA journal_mode=WAL')  # Use Write-Ahead Logging for better concurrency
    return db

@app.teardown_appcontext
def close_db(error):
    """Close database connection at end of request"""
    db = getattr(app, '_db', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('teacher', 'student')),
            full_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )''')

        db.execute('''CREATE TABLE IF NOT EXISTS teacher_students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES users (id),
            FOREIGN KEY (student_id) REFERENCES users (id),
            UNIQUE(teacher_id, student_id)
        )''')

        db.execute('''CREATE TABLE IF NOT EXISTS homework (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT,
            file_path TEXT,
            file_size INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES users (id)
        )''')

        db.execute('''CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            homework_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            answer TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (homework_id) REFERENCES homework (id),
            FOREIGN KEY (student_id) REFERENCES users (id),
            UNIQUE(homework_id, student_id)
        )''')

        db.commit()

def hash_password(password):
    """Hash a password using SHA-256 with salt"""
    salt = os.environ.get('PASSWORD_SALT', 'default_salt_change_in_production')
    return hashlib.sha256((password + salt).encode()).hexdigest()

def verify_password(password, password_hash):
    """Verify a password against its hash"""
    return hash_password(password) == password_hash

# Authentication decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this page')
                return redirect(url_for('login'))

            if session.get('role') not in roles:
                flash('You do not have permission to access this page')
                return redirect(url_for('dashboard'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_size(file):
    """Get file size in bytes"""
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    return size

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        full_name = request.form['full_name'].strip()
        role = request.form['role']

        # Validation
        if not all([username, email, password, full_name, role]):
            flash('All fields are required')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match')
            return redirect(url_for('register'))

        if len(password) < 6:
            flash('Password must be at least 6 characters long')
            return redirect(url_for('register'))

        if role not in ['teacher', 'student']:
            flash('Invalid role selected')
            return redirect(url_for('register'))

        try:
            db = get_db()
            password_hash = hash_password(password)

            db.execute('''INSERT INTO users (username, email, password_hash, role, full_name)
                         VALUES (?, ?, ?, ?, ?)''',
                      (username, email, password_hash, role, full_name))
            db.commit()

            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))

        except sqlite3.IntegrityError as e:
            if 'username' in str(e):
                flash('Username already exists')
            elif 'email' in str(e):
                flash('Email already exists')
            else:
                flash('Registration failed. Please try again.')
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        if not username or not password:
            flash('Username and password are required')
            return redirect(url_for('login'))

        db = get_db()
        user = db.execute('SELECT * FROM users WHERE (username = ? OR email = ?) AND is_active = 1',
                         (username, username)).fetchone()

        if user and verify_password(password, user['password_hash']):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']

            flash(f'Welcome back, {user["full_name"]}!')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username/email or password')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Route-based dashboard that redirects to appropriate dashboard based on role"""
    if session['role'] == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

@app.route('/teacher/dashboard')
@role_required('teacher')
def teacher_dashboard():
    db = get_db()

    # Get teacher's homework
    homework = db.execute('''
        SELECT h.*, COUNT(s.id) as submission_count
        FROM homework h
        LEFT JOIN submissions s ON h.id = s.homework_id
        WHERE h.teacher_id = ?
        GROUP BY h.id
        ORDER BY h.created_at DESC
    ''', (session['user_id'],)).fetchall()

    # Get assigned students
    students = db.execute('''
        SELECT u.*, COUNT(s.id) as submission_count
        FROM teacher_students ts
        JOIN users u ON ts.student_id = u.id
        LEFT JOIN submissions s ON u.id = s.student_id
        WHERE ts.teacher_id = ? AND u.is_active = 1
        GROUP BY u.id
        ORDER BY u.full_name
    ''', (session['user_id'],)).fetchall()

    return render_template('teacher_dashboard.html', homework=homework, students=students)

@app.route('/student/dashboard')
@role_required('student')
def student_dashboard():
    db = get_db()

    # Get student's assigned teacher
    teacher_assignment = db.execute('''
        SELECT t.* FROM teacher_students ts
        JOIN users t ON ts.teacher_id = t.id
        WHERE ts.student_id = ? AND t.is_active = 1
    ''', (session['user_id'],)).fetchone()

    if not teacher_assignment:
        return render_template('student_dashboard.html', has_teacher=False, teacher=None, homework=[], submissions={})

    # Get homework from assigned teacher
    homework = db.execute('''
        SELECT h.*, t.full_name as teacher_name
        FROM homework h
        JOIN users t ON h.teacher_id = t.id
        WHERE h.teacher_id = ?
        ORDER BY h.created_at DESC
    ''', (teacher_assignment['id'],)).fetchall()

    # Get submission status for each homework
    submissions = {}
    for hw in homework:
        submission = db.execute('SELECT * FROM submissions WHERE homework_id = ? AND student_id = ?',
                               (hw['id'], session['user_id'])).fetchone()
        submissions[hw['id']] = submission

    return render_template('student_dashboard.html', has_teacher=True, teacher=teacher_assignment, homework=homework, submissions=submissions)

@app.route('/student/join_teacher', methods=['POST'])
@role_required('student')
def join_teacher():
    teacher_id_str = request.form.get('teacher_id', '').strip()
    if not teacher_id_str:
        flash('Please enter a teacher ID')
        return redirect(url_for('student_dashboard'))
    
    try:
        teacher_id = int(teacher_id_str)
    except ValueError:
        flash('Invalid teacher ID format')
        return redirect(url_for('student_dashboard'))
    
    db = get_db()
    
    # Check if teacher exists and is active
    teacher = db.execute('SELECT * FROM users WHERE id = ? AND role = ? AND is_active = 1', 
                        (teacher_id, 'teacher')).fetchone()
    
    if not teacher:
        flash('Teacher not found or inactive')
        return redirect(url_for('student_dashboard'))
    
    # Check if already assigned to this teacher
    existing = db.execute('SELECT * FROM teacher_students WHERE student_id = ? AND teacher_id = ?', 
                         (session['user_id'], teacher_id)).fetchone()
    
    if existing:
        flash('You are already assigned to this teacher')
        return redirect(url_for('student_dashboard'))
    
    # Remove any existing assignments for this student (allow only one teacher)
    db.execute('DELETE FROM teacher_students WHERE student_id = ?', (session['user_id'],))
    
    # Add new assignment
    db.execute('INSERT INTO teacher_students (teacher_id, student_id) VALUES (?, ?)', 
              (teacher_id, session['user_id']))
    db.commit()
    
    flash(f'Successfully joined teacher {teacher["full_name"]}')
    return redirect(url_for('student_dashboard'))

@app.route('/upload_homework', methods=['GET', 'POST'])
@role_required('teacher')
def upload_homework():
    if request.method == 'POST':
        title = request.form['title'].strip()
        description = request.form['description'].strip()
        subject = request.form['subject'].strip()
        due_date = request.form.get('due_date', '').strip()

        # Validation
        if not all([title, description, subject]):
            flash('Title, description, and subject are required')
            return redirect(url_for('upload_homework'))

        file_path = None
        file_size = 0

        if 'homework_file' in request.files:
            file = request.files['homework_file']
            if file and file.filename != '':
                if not allowed_file(file.filename):
                    flash('File type not allowed. Allowed types: PDF, DOC, DOCX, TXT, JPG, JPEG, PNG')
                    return redirect(url_for('upload_homework'))

                # Check file size
                file_size = get_file_size(file)
                if file_size > MAX_FILE_SIZE:
                    flash(f'File size too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB')
                    return redirect(url_for('upload_homework'))

                filename = secure_filename(file.filename)
                # Add timestamp to avoid filename conflicts
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)

        try:
            db = get_db()
            db.execute('''INSERT INTO homework (teacher_id, title, description, subject, due_date, file_path, file_size)
                         VALUES (?, ?, ?, ?, ?, ?, ?)''',
                      (session['user_id'], title, description, subject, due_date, file_path, file_size))
            db.commit()

            flash('Homework uploaded successfully!')
            return redirect(url_for('teacher_dashboard'))

        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            flash('Failed to upload homework. Please try again.')
            # Clean up uploaded file if database insert failed
            if file_path and os.path.exists(file_path):
                os.remove(file_path)

    return render_template('upload_homework.html')

@app.route('/submit_homework/<int:homework_id>', methods=['POST'])
@role_required('student')
def submit_homework(homework_id):
    answer = request.form['answer'].strip()

    if not answer:
        flash('Answer cannot be empty')
        return redirect(url_for('student_dashboard'))

    # Verify student has access to this homework (belongs to their teacher)
    db = get_db()
    homework = db.execute('''
        SELECT h.* FROM homework h
        JOIN teacher_students ts ON h.teacher_id = ts.teacher_id
        WHERE h.id = ? AND ts.student_id = ?
    ''', (homework_id, session['user_id'])).fetchone()

    if not homework:
        flash('You do not have permission to submit to this homework')
        return redirect(url_for('student_dashboard'))

    try:
        # Check if already submitted
        existing = db.execute('SELECT * FROM submissions WHERE homework_id = ? AND student_id = ?',
                             (homework_id, session['user_id'])).fetchone()

        if existing:
            # Update existing submission
            db.execute('UPDATE submissions SET answer = ?, timestamp = CURRENT_TIMESTAMP WHERE id = ?',
                      (answer, existing['id']))
            flash('Homework submission updated successfully!')
        else:
            # Create new submission
            db.execute('INSERT INTO submissions (homework_id, student_id, answer) VALUES (?, ?, ?)',
                      (homework_id, session['user_id'], answer))
            flash('Homework submitted successfully!')

        db.commit()
        return redirect(url_for('student_dashboard'))

    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        flash('Failed to submit homework. Please try again.')
        return redirect(url_for('student_dashboard'))

@app.route('/view_submissions/<int:homework_id>')
@role_required('teacher')
def view_submissions(homework_id):
    db = get_db()

    # Verify teacher owns this homework
    homework = db.execute('SELECT * FROM homework WHERE id = ? AND teacher_id = ?',
                         (homework_id, session['user_id'])).fetchone()

    if not homework:
        flash('Homework not found or access denied')
        return redirect(url_for('teacher_dashboard'))

    submissions = db.execute('''
        SELECT s.*, u.username, u.full_name
        FROM submissions s
        JOIN users u ON s.student_id = u.id
        WHERE s.homework_id = ? AND u.is_active = 1
        ORDER BY s.timestamp DESC
    ''', (homework_id,)).fetchall()

    return render_template('view_submissions.html', homework=homework, submissions=submissions)

@app.route('/teacher/students')
@role_required('teacher')
def teacher_students():
    """View and manage teacher's assigned students"""
    db = get_db()

    # Get all students assigned to this teacher
    students = db.execute('''
        SELECT u.*, ts.assigned_at, COUNT(s.id) as submission_count
        FROM teacher_students ts
        JOIN users u ON ts.student_id = u.id
        LEFT JOIN submissions s ON u.id = s.student_id
        WHERE ts.teacher_id = ? AND u.is_active = 1
        GROUP BY u.id
        ORDER BY u.full_name
    ''', (session['user_id'],)).fetchall()

    # Get unassigned students (for the teacher to request or admin to assign)
    unassigned_students = db.execute('''
        SELECT u.*
        FROM users u
        WHERE u.role = 'student' AND u.is_active = 1
        AND u.id NOT IN (
            SELECT student_id FROM teacher_students WHERE teacher_id = ?
        )
        ORDER BY u.full_name
    ''', (session['user_id'],)).fetchall()

    return render_template('teacher_students.html', students=students, unassigned_students=unassigned_students)

@app.route('/teacher/remove_student/<int:student_id>', methods=['POST'])
@role_required('teacher')
def remove_student(student_id):
    """Remove a student from teacher's class"""
    db = get_db()

    # Verify the student is assigned to this teacher
    assignment = db.execute('''
        SELECT id FROM teacher_students WHERE teacher_id = ? AND student_id = ?
    ''', (session['user_id'], student_id)).fetchone()

    if not assignment:
        flash('Student not found in your class')
        return redirect(url_for('teacher_students'))

    try:
        db.execute('DELETE FROM teacher_students WHERE id = ?', (assignment['id'],))
        db.commit()
        flash('Student removed from your class successfully')
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        flash('Failed to remove student')

    return redirect(url_for('teacher_students'))

@app.route('/teacher/add_student', methods=['POST'])
@role_required('teacher')
def add_student():
    """Create a new student account and assign to teacher"""
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip().lower()
    full_name = request.form.get('full_name', '').strip()
    password = request.form.get('password', '')

    # Validation
    if not all([username, email, full_name, password]):
        flash('All fields are required')
        return redirect(url_for('teacher_students'))

    if len(password) < 6:
        flash('Password must be at least 6 characters long')
        return redirect(url_for('teacher_students'))

    db = get_db()
    password_hash = hash_password(password)

    try:
        # Create student account
        cursor = db.execute('''INSERT INTO users (username, email, password_hash, role, full_name)
                             VALUES (?, ?, ?, ?, ?)''',
                          (username, email, password_hash, 'student', full_name))
        student_id = cursor.lastrowid

        # Assign student to teacher
        db.execute('INSERT INTO teacher_students (teacher_id, student_id) VALUES (?, ?)',
                  (session['user_id'], student_id))
        db.commit()

        flash(f'Student {full_name} created and assigned to your class successfully')
    except sqlite3.IntegrityError as e:
        if 'username' in str(e):
            flash('Username already exists')
        elif 'email' in str(e):
            flash('Email already exists')
        else:
            flash('Failed to create student account')
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        flash('Failed to create student account')

    return redirect(url_for('teacher_students'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)