# 🎓 Student Management System
### Django + MySQL | Full-Featured Academic Portal

---

## 📋 Features

| Module | Features |
|---|---|
| **Students** | Add / Edit / Delete / Search / Filter / Profile view |
| **Courses** | CRUD with enrollment count, credits, instructor |
| **Departments** | Manage departments with stats |
| **Enrollments** | Enroll students in courses, track status |
| **Attendance** | Mark Present / Absent / Late / Excused per course |
| **Grades** | Record marks, auto-calculate grade points & GPA |
| **Reports** | Grade distribution chart, top students, attendance rate |
| **Dashboard** | Live stats cards, department pie chart, quick links |
| **Admin Panel** | Full Django admin for all models |
| **Auth** | Login / Logout with session management |

---

## 🗂️ Project Structure

```
student_management/
├── manage.py
├── requirements.txt
├── setup_mysql.sql          ← Run this first in MySQL
│
├── student_management/      ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── students/                ← Main app
    ├── models.py            ← Student, Course, Department, Enrollment, Attendance, Grade
    ├── views.py             ← All CRUD + dashboard + reports views
    ├── urls.py              ← URL routing
    ├── forms.py             ← All Django forms
    ├── admin.py             ← Admin registrations
    ├── apps.py
    ├── management/
    │   └── commands/
    │       └── seed_data.py ← Sample data loader
    └── templates/
        └── students/
            ├── base.html
            ├── login.html
            ├── dashboard.html
            ├── student_list.html
            ├── student_detail.html
            ├── student_form.html
            ├── course_list.html
            ├── course_form.html
            ├── department_list.html
            ├── department_form.html
            ├── enrollment_list.html
            ├── enrollment_form.html
            ├── attendance_list.html
            ├── attendance_form.html
            ├── grade_list.html
            ├── grade_form.html
            ├── reports.html
            └── confirm_delete.html
```

---

## ⚙️ Setup Instructions

### Step 1 — Prerequisites
```bash
Python 3.10+
MySQL 8.0+
pip
```

### Step 2 — Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

> **Note for Linux/macOS:** You may need to install MySQL development headers first:
> ```bash
> sudo apt install libmysqlclient-dev   # Ubuntu/Debian
> brew install mysql-client              # macOS
> ```

### Step 4 — Set Up MySQL Database
Open your MySQL client and run:
```bash
mysql -u root -p < setup_mysql.sql
```
Or paste the contents of `setup_mysql.sql` manually.

### Step 5 — Configure Database in settings.py
Edit `student_management/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'student_management_db',
        'USER': 'root',          # your MySQL username
        'PASSWORD': 'your_password',  # your MySQL password
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### Step 6 — Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 7 — Create Admin User
```bash
python manage.py createsuperuser
```

### Step 8 — (Optional) Load Sample Data
```bash
python manage.py seed_data
```
This creates:
- 5 Departments
- 10 Courses
- 20 Students
- Enrollments, Attendance & Grades
- Admin login: `admin` / `admin123`

### Step 9 — Run the Server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🌐 URL Routes

| URL | Page |
|---|---|
| `/` | Dashboard |
| `/login/` | Login |
| `/students/` | Student list |
| `/students/add/` | Add student |
| `/students/<id>/` | Student profile |
| `/courses/` | Course list |
| `/departments/` | Department list |
| `/enrollments/` | Enrollment list |
| `/attendance/` | Attendance records |
| `/grades/` | Grade records |
| `/reports/` | Reports & analytics |
| `/admin/` | Django admin panel |

---

## 🛠️ Tech Stack

- **Backend:** Python 3.10+, Django 4.2
- **Database:** MySQL 8.0 via `mysqlclient`
- **Frontend:** Bootstrap 5.3, Font Awesome 6, Chart.js
- **Auth:** Django built-in authentication

---

## 📝 Notes

- Change `SECRET_KEY` in `settings.py` before production deployment
- Set `DEBUG = False` in production
- Configure `ALLOWED_HOSTS` for your domain
- Use `STATIC_ROOT` and run `collectstatic` for production
