# Student Registration Management System (SRMS)

A comprehensive Flask-based web application for managing student registrations with admin and student portals.

## Features

- **Student Registration**: Easy student signup with validation
- **Student Login**: Secure login with session management
- **Admin Portal**: Complete admin dashboard for managing students
- **Profile Management**: View and edit student profiles
- **Search Functionality**: Real-time search for students
- **Database**: SQLite database with pre-populated sample data
- **Security**: Password hashing with werkzeug security
- **Responsive Design**: Bootstrap 5 for mobile-friendly UI

## Project Structure

```
student_registration/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── database/
│   └── student_registration.db  # SQLite database (auto-created)
├── templates/
│   ├── base.html            # Base template
│   ├── login.html           # Student login page
│   ├── register.html        # Student registration page
│   ├── dashboard.html       # Student dashboard
│   ├── admin_login.html     # Admin login page
│   ├── admin_dashboard.html # Admin dashboard
│   ├── profile.html         # Student profile page
│   ├── edit_student.html    # Edit student profile page
│   └── forgot_password.html # Password recovery page
├── static/
│   ├── css/
│   │   └── style.css        # Custom CSS styles
│   ├── js/
│   │   └── main.js          # JavaScript functionality
│   └── images/              # Image assets
```

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Setup Steps

1. **Navigate to the project directory**:
   ```bash
   cd student_registration
   ```

2. **Create a Virtual Environment** (Recommended):
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment**:

   **On Windows (PowerShell)**:
   ```bash
   .\venv\Scripts\Activate.ps1
   ```

   **On Windows (Command Prompt)**:
   ```bash
   venv\Scripts\activate.bat
   ```

   **On macOS/Linux**:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Access the application**:
   - Open your web browser and go to: `http://localhost:5000`

7. **Deactivate Virtual Environment** (when done):
   ```bash
   deactivate
   ```

## Default Credentials

### Admin Account
- **Email**: `admin@srms.edu`
- **Password**: `Admin@123`

### Sample Student Accounts
Multiple sample students are pre-loaded in the database. Here are a few examples:

| Name | Email | Password | USN |
|------|-------|----------|-----|
| Rahul Sharma | rahul@student.edu | Rahul@123 | 1RN21CS001 |
| Priya Nair | priya@student.edu | Priya@123 | 1RN21EC042 |
| Arjun Mehta | arjun@student.edu | Arjun@123 | 1RN21ME015 |
| Sneha Reddy | sneha@student.edu | Sneha@123 | 1RN22CS033 |
| Kiran Patil | kiran@student.edu | Kiran@123 | 1RN22CE011 |

## Usage

### For Students

1. **Login/Register**:
   - Access the login page at `/login`
   - Create new account at `/register`

2. **Dashboard**:
   - View all registered students
   - Search students by name, USN, department, or email
   - View profile statistics

3. **Profile**:
   - View personal profile at `/profile`
   - Edit profile information at `/edit/<id>`

### For Admins

1. **Admin Login**:
   - Access admin login at `/admin/login`

2. **Admin Dashboard**:
   - View all students and statistics
   - View individual student profiles
   - Edit student information
   - Delete student records

## Database Schema

### Students Table
```sql
CREATE TABLE students (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname    TEXT NOT NULL,
    usn         TEXT UNIQUE NOT NULL,
    department  TEXT NOT NULL,
    dob         TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL,
    mobile      TEXT NOT NULL,
    address     TEXT NOT NULL,
    gender      TEXT NOT NULL,
    category    TEXT NOT NULL,
    semester    TEXT NOT NULL,
    password    TEXT NOT NULL,
    photo       TEXT DEFAULT NULL,
    created_at  TEXT DEFAULT CURRENT_TIMESTAMP
)
```

### Admins Table
```sql
CREATE TABLE admins (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email    TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
```

## Available Routes

### Public Routes
- `GET /` - Redirect to login
- `GET /login` - Student login page
- `POST /login` - Process student login
- `GET /register` - Student registration page
- `POST /register` - Process student registration
- `GET /admin/login` - Admin login page
- `POST /admin/login` - Process admin login
- `GET /forgot-password` - Password recovery page

### Protected Routes (Student)
- `GET /dashboard` - Student dashboard (login required)
- `GET /profile` - Student profile (login required)
- `GET /edit/<id>` - Edit student profile (login required)
- `GET /api/search` - Search students (AJAX, login required)

### Protected Routes (Admin)
- `GET /admin/dashboard` - Admin dashboard (admin required)
- `GET /admin/student/<id>` - View student details (admin required)
- `GET /edit/<id>` - Edit student profile (admin required)
- `POST /admin/delete/<id>` - Delete student (admin required)

### Utility Routes
- `GET /logout` - Logout current user

## Technologies Used

- **Backend**: Flask 2.3.3
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Security**: Werkzeug (password hashing)

## Features Explanation

### Authentication
- Session-based authentication for students and admins
- Password hashing using Werkzeug's `generate_password_hash` and `check_password_hash`
- Remember me functionality for students

### Validation
- Email format validation
- Mobile number validation (10 digits)
- Password strength requirements
- Unique constraints on email and USN

### Search
- Real-time AJAX search functionality
- Search by name, USN, department, or email

### Dashboard
- Statistics dashboard showing:
  - Total students
  - Computer Science department count
  - New students (last 30 days)
  - Active students

## Security Features

- Session management with secret key
- Password hashing for all users
- SQL parameter binding to prevent SQL injection
- Admin-only decorators for protected routes
- Login required decorators for student routes

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify the port in the last line of `app.py`:
```python
app.run(debug=True, port=5001)  # Change to another port
```

### Database Issues
To reset the database, delete `database/student_registration.db` and restart the application. A fresh database will be created automatically.

### Module Not Found
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Future Enhancements

- Email-based password reset functionality
- Student photo upload
- Course enrollment system
- Grades and marks management
- Attendance tracking
- Export student data to CSV/PDF
- Email notifications
- Two-factor authentication

## License

This project is open source and available under the MIT License.

## Support

For issues, feature requests, or contributions, please feel free to contribute to this project.

---

**Last Updated**: May 18, 2026
