"""
Management command to populate the database with sample data.
Run with: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from students.models import Department, Course, Student, Enrollment, Attendance, Grade
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Seeds the database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@sms.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('✓ Superuser created  (username: admin / password: admin123)'))

        # Departments
        depts_data = [
            ('Computer Science', 'CS', 'Department of Computer Science & Engineering'),
            ('Electronics', 'EC', 'Department of Electronics & Communication'),
            ('Mechanical', 'ME', 'Department of Mechanical Engineering'),
            ('Civil', 'CE', 'Department of Civil Engineering'),
            ('Mathematics', 'MA', 'Department of Mathematics & Statistics'),
        ]
        depts = []
        for name, code, desc in depts_data:
            d, _ = Department.objects.get_or_create(code=code, defaults={'name': name, 'description': desc})
            depts.append(d)
        self.stdout.write(self.style.SUCCESS(f'✓ {len(depts)} departments created'))

        # Courses
        courses_data = [
            ('Data Structures', 'CS101', depts[0], 4, 'Dr. Sharma'),
            ('Algorithms', 'CS102', depts[0], 3, 'Dr. Patel'),
            ('Database Systems', 'CS201', depts[0], 4, 'Dr. Mehta'),
            ('Digital Electronics', 'EC101', depts[1], 4, 'Dr. Joshi'),
            ('Signal Processing', 'EC201', depts[1], 3, 'Dr. Reddy'),
            ('Thermodynamics', 'ME101', depts[2], 4, 'Dr. Kumar'),
            ('Fluid Mechanics', 'ME201', depts[2], 3, 'Dr. Singh'),
            ('Structural Analysis', 'CE101', depts[3], 4, 'Dr. Gupta'),
            ('Linear Algebra', 'MA101', depts[4], 3, 'Dr. Verma'),
            ('Probability & Stats', 'MA201', depts[4], 3, 'Dr. Rao'),
        ]
        courses = []
        for name, code, dept, credits, instructor in courses_data:
            c, _ = Course.objects.get_or_create(code=code, defaults={
                'name': name, 'department': dept, 'credits': credits, 'instructor': instructor
            })
            courses.append(c)
        self.stdout.write(self.style.SUCCESS(f'✓ {len(courses)} courses created'))

        # Students
        first_names = ['Aarav', 'Priya', 'Rohit', 'Sneha', 'Vikram', 'Ananya', 'Kiran', 'Divya', 'Arjun', 'Meera',
                        'Siddharth', 'Pooja', 'Rahul', 'Kavya', 'Aditya', 'Nisha', 'Suresh', 'Lakshmi', 'Vijay', 'Riya']
        last_names = ['Sharma', 'Patel', 'Kumar', 'Singh', 'Joshi', 'Reddy', 'Mehta', 'Gupta', 'Verma', 'Nair']
        statuses = ['active', 'active', 'active', 'active', 'inactive', 'graduated']
        genders = ['M', 'F', 'M', 'F', 'M', 'F', 'M', 'F', 'M', 'F']

        students = []
        for i in range(1, 21):
            sid = f'STU{str(i).zfill(4)}'
            fn = first_names[i - 1]
            ln = random.choice(last_names)
            dept = random.choice(depts)
            s, created = Student.objects.get_or_create(student_id=sid, defaults={
                'first_name': fn,
                'last_name': ln,
                'email': f'{fn.lower()}.{ln.lower()}{i}@student.edu',
                'phone': f'9{random.randint(100000000, 999999999)}',
                'gender': genders[i % 10],
                'date_of_birth': date(2000 + (i % 5), (i % 12) + 1, (i % 28) + 1),
                'department': dept,
                'status': random.choice(statuses),
                'address': f'{i}, College Road, Kolhapur, Maharashtra',
            })
            students.append(s)
        self.stdout.write(self.style.SUCCESS(f'✓ {len(students)} students created'))

        # Enrollments
        enroll_count = 0
        for student in students:
            dept_courses = [c for c in courses if c.department == student.department]
            other_courses = [c for c in courses if c.department != student.department]
            chosen = dept_courses + random.sample(other_courses, min(2, len(other_courses)))
            for course in chosen[:4]:
                _, created = Enrollment.objects.get_or_create(
                    student=student, course=course,
                    defaults={'status': 'active'}
                )
                if created:
                    enroll_count += 1
        self.stdout.write(self.style.SUCCESS(f'✓ {enroll_count} enrollments created'))

        # Attendance
        att_count = 0
        statuses_att = ['present', 'present', 'present', 'absent', 'late']
        for enrollment in Enrollment.objects.all()[:80]:
            for days_ago in range(14, 0, -1):
                att_date = date.today() - timedelta(days=days_ago)
                if att_date.weekday() < 5:  # weekdays only
                    _, created = Attendance.objects.get_or_create(
                        student=enrollment.student,
                        course=enrollment.course,
                        date=att_date,
                        defaults={'status': random.choice(statuses_att)}
                    )
                    if created:
                        att_count += 1
        self.stdout.write(self.style.SUCCESS(f'✓ {att_count} attendance records created'))

        # Grades
        grade_options = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'D', 'F']
        marks_map = {
            'A+': (95, 100), 'A': (85, 94), 'A-': (80, 84),
            'B+': (75, 79), 'B': (70, 74), 'B-': (65, 69),
            'C+': (60, 64), 'C': (55, 59), 'D': (45, 54), 'F': (0, 44),
        }
        grade_count = 0
        for enrollment in Enrollment.objects.all()[:60]:
            grade = random.choice(grade_options)
            lo, hi = marks_map[grade]
            marks = random.randint(lo, hi)
            _, created = Grade.objects.get_or_create(
                student=enrollment.student,
                course=enrollment.course,
                defaults={
                    'marks_obtained': marks,
                    'total_marks': 100,
                    'grade': grade,
                    'exam_date': date.today() - timedelta(days=random.randint(5, 30)),
                }
            )
            if created:
                grade_count += 1
        self.stdout.write(self.style.SUCCESS(f'✓ {grade_count} grade records created'))

        self.stdout.write(self.style.SUCCESS('\n🎉 Sample data seeded successfully!'))
        self.stdout.write('   Login: admin / admin123')
