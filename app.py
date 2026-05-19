from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, re
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'srms_secret_key_2024'

DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'student_registration.db')

# ── Database Setup ──────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()

    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS students (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname   TEXT NOT NULL,
    usn        TEXT UNIQUE NOT NULL,
    department TEXT NOT NULL,
    dob        TEXT NOT NULL,
    email      TEXT UNIQUE NOT NULL,
    mobile     TEXT NOT NULL,
    address    TEXT NOT NULL,
    gender     TEXT NOT NULL,
    category   TEXT NOT NULL,
    semester   TEXT NOT NULL,
    password   TEXT NOT NULL,
    photo      TEXT DEFAULT NULL,
    status     TEXT DEFAULT 'Active',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)''')

# ===== FIX OLD DATABASE COLUMNS =====

    columns = cur.execute("PRAGMA table_info(students)").fetchall()
    column_names = [column[1] for column in columns]

    if 'status' not in column_names:
     cur.execute(
        "ALTER TABLE students ADD COLUMN status TEXT DEFAULT 'Active'"
     )

    if 'created_at' not in column_names:
      cur.execute(
        "ALTER TABLE students ADD COLUMN created_at TEXT DEFAULT CURRENT_TIMESTAMP"
    )
     

    cur.execute('''CREATE TABLE IF NOT EXISTS admins (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email    TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')

    # Default admin
    existing = cur.execute("SELECT id FROM admins WHERE email='admin@srms.edu'").fetchone()
    if not existing:
        cur.execute("INSERT INTO admins (username, email, password) VALUES (?, ?, ?)",
                    ('admin', 'admin@srms.edu', generate_password_hash('Admin@123')))

    # Sample students
    samples = [
        ('Rahul Sharma',    '1RN21CS001', 'Computer Science',    '2003-05-14', 'rahul@student.edu',   '9876543210', '12 MG Road, Bengaluru', 'Male',   'General', '5th Sem', generate_password_hash('Rahul@123')),
        ('Priya Nair',      '1RN21EC042', 'Electronics & Comm',  '2003-08-22', 'priya@student.edu',   '9876543211', '45 Koramangala, Bengaluru', 'Female', 'OBC',     '5th Sem', generate_password_hash('Priya@123')),
        ('Arjun Mehta',     '1RN21ME015', 'Mechanical Engg',     '2002-11-30', 'arjun@student.edu',   '9876543212', '78 Jayanagar, Bengaluru', 'Male',   'SC',      '5th Sem', generate_password_hash('Arjun@123')),
        ('Sneha Reddy',     '1RN22CS033', 'Computer Science',    '2004-03-17', 'sneha@student.edu',   '9876543213', '23 Whitefield, Bengaluru', 'Female', 'General', '3rd Sem', generate_password_hash('Sneha@123')),
        ('Kiran Patil',     '1RN22CE011', 'Civil Engineering',   '2004-07-09', 'kiran@student.edu',   '9876543214', '56 Rajajinagar, Bengaluru', 'Male',  'ST',      '3rd Sem', generate_password_hash('Kiran@123')),
        ('Ananya Iyer',     '1RN21IS027', 'Info Science',        '2003-01-25', 'ananya@student.edu',  '9876543215', '89 Indiranagar, Bengaluru', 'Female','OBC',     '5th Sem', generate_password_hash('Ananya@123')),
        ('Deepak Kumar',    '1RN23CS010', 'Computer Science',    '2005-06-03', 'deepak@student.edu',  '9876543216', '34 BTM Layout, Bengaluru', 'Male',   'General', '1st Sem', generate_password_hash('Deepak@123')),
        ('Meera Thomas',    '1RN21EE019', 'Electrical Engg',     '2003-09-11', 'meera@student.edu',   '9876543217', '67 HSR Layout, Bengaluru', 'Female', 'General', '5th Sem', generate_password_hash('Meera@123')),
    ]
    for s in samples:
        try:
            cur.execute('''INSERT INTO students
                (fullname,usn,department,dob,email,mobile,address,gender,category,semester,password)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)''', s)
        except sqlite3.IntegrityError:
            pass

    conn.commit()
    conn.close()

# ── Auth Decorator ──────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapper

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Admin access required.', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return wrapper

# ── Routes ──────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return redirect(url_for('login'))

# Student Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        remember = request.form.get('remember')
        if not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('login.html')
        conn = get_db()
        student = conn.execute("SELECT * FROM students WHERE email=?", (email,)).fetchone()
        conn.close()
        if student and check_password_hash(student['password'], password):
            session['user_id']   = student['id']
            session['user_name'] = student['fullname']
            session['user_usn']  = student['usn']
            if remember:
                app.permanent_session_lifetime = __import__('datetime').timedelta(days=7)
                session.permanent = True
            flash(f'Welcome back, {student["fullname"]}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')

# Admin Login
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if 'admin_id' in session:
        return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        conn = get_db()
        admin = conn.execute("SELECT * FROM admins WHERE email=?", (email,)).fetchone()
        conn.close()
        if admin and check_password_hash(admin['password'], password):
            session['admin_id']   = admin['id']
            session['admin_name'] = admin['username']
            flash('Admin login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = {k: v.strip() for k, v in request.form.items()}
        errors = []
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', data.get('email','')):
            errors.append('Invalid email address.')
        if not re.match(r'^\d{10}$', data.get('mobile','')):
            errors.append('Mobile must be 10 digits.')
        if data.get('password') != data.get('confirm_password'):
            errors.append('Passwords do not match.')
        if len(data.get('password','')) < 6:
            errors.append('Password must be at least 6 characters.')
        required = ['fullname','usn','department','dob','email','mobile','address','gender','category','semester','password']
        for field in required:
            if not data.get(field):
                errors.append(f'{field.replace("_"," ").title()} is required.')
        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('register.html', form_data=data)
        conn = get_db()
        try:
            conn.execute('''INSERT INTO students
                (fullname,usn,department,dob,email,mobile,address,gender,category,semester,password)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                (data['fullname'], data['usn'], data['department'], data['dob'],
                 data['email'], data['mobile'], data['address'], data['gender'],
                 data['category'], data['semester'], generate_password_hash(data['password'])))
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError as e:
            if 'email' in str(e):
                flash('Email already registered.', 'danger')
            elif 'usn' in str(e):
                flash('USN already registered.', 'danger')
            else:
                flash('Registration failed. Try again.', 'danger')
        finally:
            conn.close()
    return render_template('register.html', form_data={})

# Student Dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    conn  = get_db()
    stats = {
        'total':   conn.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        'cs':      conn.execute("SELECT COUNT(*) FROM students WHERE department='Computer Science'").fetchone()[0],
        'new':     conn.execute("SELECT COUNT(*) FROM students WHERE created_at >= date('now','-30 days')").fetchone()[0],
        'active':  conn.execute("SELECT COUNT(*) FROM students WHERE status='Active'").fetchone()[0],
    }
    students = conn.execute("SELECT id,fullname,usn,department,semester,gender,email,mobile,status FROM students ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('dashboard.html', stats=stats, students=students)

# Admin Dashboard
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn  = get_db()
    stats = {
        'total':  conn.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        'cs':     conn.execute("SELECT COUNT(*) FROM students WHERE department='Computer Science'").fetchone()[0],
        'new':    conn.execute("SELECT COUNT(*) FROM students WHERE created_at >= date('now','-30 days')").fetchone()[0],
        'active': conn.execute("SELECT COUNT(*) FROM students WHERE status='Active'").fetchone()[0],
    }
    students = conn.execute("SELECT id,fullname,usn,department,semester,gender,email,mobile,status FROM students ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('admin_dashboard.html', stats=stats, students=students)

# Profile
@app.route('/profile')
@login_required
def profile():
    conn    = get_db()
    student = conn.execute("SELECT * FROM students WHERE id=?", (session['user_id'],)).fetchone()
    conn.close()
    if not student:
        flash('Profile not found.', 'danger')
        return redirect(url_for('dashboard'))
    return render_template('profile.html', student=student)

# View Student (admin)
@app.route('/admin/student/<int:sid>')
@admin_required
def view_student(sid):
    conn    = get_db()
    student = conn.execute("SELECT * FROM students WHERE id=?", (sid,)).fetchone()
    conn.close()
    return render_template('profile.html', student=student, admin_view=True)

# Edit Student
@app.route('/edit/<int:sid>', methods=['GET', 'POST'])
@login_required
def edit_student(sid):
    if session['user_id'] != sid and 'admin_id' not in session:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
    conn    = get_db()
    student = conn.execute("SELECT * FROM students WHERE id=?", (sid,)).fetchone()
    if request.method == 'POST':
        data = {k: v.strip() for k, v in request.form.items()}
        conn.execute('''UPDATE students SET fullname=?,department=?,dob=?,email=?,
            mobile=?,address=?,gender=?,category=?,semester=? WHERE id=?''',
            (data['fullname'], data['department'], data['dob'], data['email'],
             data['mobile'], data['address'], data['gender'], data['category'],
             data['semester'], sid))
        conn.commit()
        conn.close()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    conn.close()
    return render_template('edit_student.html', student=student)

# Delete Student
@app.route('/admin/delete/<int:sid>', methods=['POST'])
@admin_required
def delete_student(sid):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (sid,))
    conn.commit()
    conn.close()
    flash('Student record deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

# Search (AJAX)
@app.route('/api/search')
@login_required
def search_students():
    q = request.args.get('q', '').strip()
    conn = get_db()
    like = f'%{q}%'
    rows = conn.execute('''SELECT id,fullname,usn,department,semester,gender,email,mobile,status
        FROM students WHERE fullname LIKE ? OR usn LIKE ? OR department LIKE ? OR email LIKE ?
        ORDER BY id DESC''', (like,like,like,like)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

# Forgot Password (UI only)
@app.route('/forgot-password')
def forgot_password():
    return render_template('forgot_password.html')

# Update Student Status
@app.route('/admin/status/<int:sid>/<status>', methods=['POST'])
@admin_required
def update_status(sid, status):
    if status not in ['Active', 'Inactive', 'Suspended']:
        return jsonify({'error': 'Invalid status'}), 400
    conn = get_db()
    conn.execute("UPDATE students SET status=? WHERE id=?", (status, sid))
    conn.commit()
    conn.close()
    flash(f'Student status updated to {status}.', 'success')
    return redirect(url_for('admin_dashboard'))

# Logout
@app.route('/logout')
def logout():
    is_admin = 'admin_id' in session
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('admin_login') if is_admin else url_for('login'))

# ── Main ────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
