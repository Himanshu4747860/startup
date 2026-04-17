# Homework Management System - Enterprise Edition

A comprehensive, production-ready web application for managing homework assignments between teachers and students with advanced user management, file uploads, and role-based access control.

## 🚀 Key Features

### **User Management System**
- **Dynamic User Registration**: Teachers and students can create accounts
- **Role-Based Access Control**: Admin, Teacher, and Student roles
- **Teacher-Student Assignment**: Admins can assign students to specific teachers
- **Secure Authentication**: Password hashing with salt, session management

### **File Upload & Storage**
- **Multiple File Types**: PDF, DOC, DOCX, TXT, JPG, JPEG, PNG
- **File Size Limits**: 10MB maximum per file
- **Secure Storage**: Timestamped filenames to prevent conflicts
- **File Validation**: Server-side type and size checking

### **Scalable Architecture**
- **100+ Teachers Support**: Designed to handle multiple tuition centers
- **Teacher Isolation**: Each teacher manages only their assigned students
- **Student Isolation**: Students see only homework from their assigned teacher
- **Admin Oversight**: Complete system management and user assignment

### **Production-Ready Features**
- **Environment Variables**: Secure configuration management
- **Comprehensive Logging**: Debug and production logging levels
- **Error Handling**: Proper exception handling and user feedback
- **Security Headers**: Protection against common web vulnerabilities
- **Database Integrity**: Foreign key constraints and data validation

## File Upload Support

Teachers can now upload the following file types with homework:
- **Documents:** PDF, DOC, DOCX, TXT
- **Images:** JPG, JPEG, PNG

**Security Features:**
- File size limit: 10MB per file
- Secure filename sanitization
- Timestamped storage to prevent conflicts
- Automatic cleanup on upload failures

## User Roles & Permissions

### **Admin**
- Full system access
- User management (create, view, assign)
- System statistics and monitoring
- Teacher-student assignment management

### **Teacher**
- Upload homework with file attachments
- View only their own homework assignments
- View submissions from their assigned students
- Manage their student list

### **Student**
- View homework from their assigned teacher
- Download homework attachments
- Submit and update homework answers
- View submission status

## Database Schema

The application uses SQLite with proper relationships:

1. **users**: User accounts with roles and authentication
2. **teacher_students**: Many-to-many relationship between teachers and students
3. **homework**: Assignments with file attachments (linked to teachers)
4. **submissions**: Student answers (linked to homework and students)

## Installation

1. **Clone or download the project**
2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   - Copy `.env` file and update the values for production
   - Change `SECRET_KEY` and `PASSWORD_SALT` for security

4. **Initialize the database:**
   - The database is created automatically on first run
   - Default admin account is created: `admin` / `admin123`

## Running the Application

### Development Mode
```bash
python app.py
```

### Production Deployment
```bash
export FLASK_ENV=production
gunicorn --bind 0.0.0.0:8000 app:app
```

## Default Accounts

### **Admin Account**
- Username: `admin`
- Password: `admin123`
- Access: Full system administration

### **Sample Workflow**
1. **Admin** creates teacher and student accounts via registration
2. **Admin** assigns students to teachers
3. **Teachers** upload homework with optional file attachments
4. **Students** view and download homework, then submit answers
5. **Teachers** review student submissions

## Sample Users

The application comes with pre-configured sample users:

### Teacher
- Username: `teacher1`
- Password: `pass123`

### Students
- Username: `student1`
- Password: `pass123`
- Username: `student2`
- Password: `pass123`

## Project Structure

```
homework_management/
├── app.py                    # Main Flask application with enterprise features
├── requirements.txt          # Python dependencies (Flask, Werkzeug, python-dotenv)
├── .env                      # Environment variables (configure for production)
├── .gitignore               # Git ignore rules for security
├── homework.db              # SQLite database (auto-created)
├── uploads/                 # File storage directory (auto-created)
├── README.md                # Comprehensive documentation
├── templates/               # HTML templates
│   ├── base.html           # Base template with navigation
│   ├── login.html          # Login page with registration link
│   ├── register.html       # NEW: User registration form
│   ├── admin_dashboard.html # NEW: Admin dashboard with statistics
│   ├── admin_users.html    # NEW: User management interface
│   ├── assign_student.html # NEW: Teacher-student assignment
│   ├── teacher_dashboard.html # Enhanced teacher dashboard
│   ├── student_dashboard.html # Enhanced student dashboard
│   ├── upload_homework.html   # File upload form
│   └── view_submissions.html  # Submission viewing
└── static/
    └── style.css           # Enhanced CSS with new components
```

## 🔒 Security Features

- **Password Hashing**: SHA-256 with configurable salt
- **Session Security**: Secure session management with secret keys
- **File Upload Security**: Type validation, size limits, secure filenames
- **SQL Injection Protection**: Parameterized queries
- **XSS Protection**: Template escaping and input validation
- **CSRF Protection**: Flask-WTF integration ready

## 🚀 Production Deployment

### Environment Setup
```bash
# Set production environment
export FLASK_ENV=production
export SECRET_KEY=your_super_secret_key_here
export PASSWORD_SALT=your_unique_salt_here

# Database (consider PostgreSQL for production)
export DATABASE_URL=postgresql://user:password@localhost/homework_db
```

### Using a WSGI Server
```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn --bind 0.0.0.0:8000 --workers 4 app:app
```

### Nginx Configuration (Example)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /uploads {
        alias /path/to/your/uploads;
        expires 30d;
    }
}
```

## 📊 System Architecture

### Scalability Features
- **Stateless Design**: Easy horizontal scaling
- **Database Optimization**: Indexed queries for performance
- **File Storage**: Local storage (easily replaceable with cloud storage)
- **Session Management**: Redis-ready for distributed sessions

### Monitoring & Maintenance
- **Comprehensive Logging**: All actions logged with timestamps
- **Health Checks**: Database connectivity monitoring
- **Backup Strategy**: Database and file backup procedures
- **User Activity Tracking**: Admin dashboard with system statistics

## Database Schema

The application uses SQLite with three tables:

1. **users**: Stores user information (id, username, password, role)
2. **homework**: Stores homework assignments (id, title, description, subject, due_date)
3. **submissions**: Stores student submissions (id, homework_id, student_id, answer, timestamp)

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML, CSS
- **Authentication**: Flask sessions

## Development

The application runs in debug mode by default. For production deployment, make sure to:
- Change the `app.secret_key` to a secure random value
- Set `app.debug = False`
- Use a proper WSGI server like Gunicorn