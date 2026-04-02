from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.http import JsonResponse
from django.core.paginator import Paginator

from .models import Student, Course, Department, Enrollment, Attendance, Grade
from .forms import (
    LoginForm, StudentForm, CourseForm, DepartmentForm,
    EnrollmentForm, AttendanceForm, GradeForm, StudentSearchForm
)


# ─── Auth Views ──────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
        return redirect('dashboard')
    return render(request, 'students/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    total_students = Student.objects.count()
    active_students = Student.objects.filter(status='active').count()
    total_courses = Course.objects.count()
    total_departments = Department.objects.count()
    total_enrollments = Enrollment.objects.filter(status='active').count()

    # Attendance summary
    total_att = Attendance.objects.count()
    present_att = Attendance.objects.filter(status='present').count()
    attendance_rate = round((present_att / total_att * 100), 1) if total_att else 0

    # Recent students
    recent_students = Student.objects.select_related('department').order_by('-created_at')[:5]

    # Department-wise student count
    dept_stats = Department.objects.annotate(student_count=Count('students')).order_by('-student_count')

    context = {
        'total_students': total_students,
        'active_students': active_students,
        'total_courses': total_courses,
        'total_departments': total_departments,
        'total_enrollments': total_enrollments,
        'attendance_rate': attendance_rate,
        'recent_students': recent_students,
        'dept_stats': dept_stats,
    }
    return render(request, 'students/dashboard.html', context)


# ─── Student CRUD ────────────────────────────────────────────────────────────

@login_required
def student_list(request):
    query = request.GET.get('q')   # get search input

    if query:
        students = Student.objects.filter(name__icontains=query)
    else:
        students = Student.objects.all()

    return render(request, 'students/student_list.html', {
        'students': students,
        'query': query
    })


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    enrollments = student.enrollments.select_related('course').all()
    grades = student.grades.select_related('course').all()
    attendances = student.attendances.select_related('course').order_by('-date')[:10]
    gpa = student.get_gpa()
    return render(request, 'students/student_detail.html', {
        'student': student,
        'enrollments': enrollments,
        'grades': grades,
        'attendances': attendances,
        'gpa': gpa,
    })


@login_required
def student_create(request):
    form = StudentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        student = form.save()
        messages.success(request, f'Student {student.get_full_name()} created successfully!')
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, request.FILES or None, instance=student)
    if form.is_valid():
        form.save()
        messages.success(request, f'Student {student.get_full_name()} updated successfully!')
        return redirect('student_detail', pk=pk)
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student', 'student': student})


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.get_full_name()
        student.delete()
        messages.success(request, f'Student {name} deleted successfully!')
        return redirect('student_list')
    return render(request, 'students/confirm_delete.html', {'object': student, 'type': 'Student'})


# ─── Course CRUD ─────────────────────────────────────────────────────────────

@login_required
def course_list(request):
    courses = Course.objects.select_related('department').annotate(
        enrolled_count=Count('enrollments', filter=Q(enrollments__status='active'))
    )
    return render(request, 'students/course_list.html', {'courses': courses})


@login_required
def course_create(request):
    form = CourseForm(request.POST or None)
    if form.is_valid():
        course = form.save()
        messages.success(request, f'Course {course.name} created successfully!')
        return redirect('course_list')
    return render(request, 'students/course_form.html', {'form': form, 'title': 'Add Course'})


@login_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if form.is_valid():
        form.save()
        messages.success(request, f'Course {course.name} updated!')
        return redirect('course_list')
    return render(request, 'students/course_form.html', {'form': form, 'title': 'Edit Course', 'course': course})


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        name = course.name
        course.delete()
        messages.success(request, f'Course {name} deleted!')
        return redirect('course_list')
    return render(request, 'students/confirm_delete.html', {'object': course, 'type': 'Course'})


# ─── Department CRUD ─────────────────────────────────────────────────────────

@login_required
def department_list(request):
    departments = Department.objects.annotate(
        student_count=Count('students'),
        course_count=Count('courses')
    )
    return render(request, 'students/department_list.html', {'departments': departments})


@login_required
def department_create(request):
    form = DepartmentForm(request.POST or None)
    if form.is_valid():
        dept = form.save()
        messages.success(request, f'Department {dept.name} created!')
        return redirect('department_list')
    return render(request, 'students/department_form.html', {'form': form, 'title': 'Add Department'})


@login_required
def department_edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if form.is_valid():
        form.save()
        messages.success(request, f'Department {dept.name} updated!')
        return redirect('department_list')
    return render(request, 'students/department_form.html', {'form': form, 'title': 'Edit Department', 'dept': dept})


@login_required
def department_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        name = dept.name
        dept.delete()
        messages.success(request, f'Department {name} deleted!')
        return redirect('department_list')
    return render(request, 'students/confirm_delete.html', {'object': dept, 'type': 'Department'})


# ─── Enrollment ──────────────────────────────────────────────────────────────

@login_required
def enrollment_list(request):
    enrollments = Enrollment.objects.select_related('student', 'course').order_by('-enrolled_on')
    paginator = Paginator(enrollments, 15)
    page = request.GET.get('page')
    enrollments = paginator.get_page(page)
    return render(request, 'students/enrollment_list.html', {'enrollments': enrollments})


@login_required
def enrollment_create(request):
    form = EnrollmentForm(request.POST or None)
    if form.is_valid():
        enrollment = form.save()
        messages.success(request, f'Enrollment created for {enrollment.student.get_full_name()}!')
        return redirect('enrollment_list')
    return render(request, 'students/enrollment_form.html', {'form': form, 'title': 'New Enrollment'})


@login_required
def enrollment_delete(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    if request.method == 'POST':
        enrollment.delete()
        messages.success(request, 'Enrollment removed!')
        return redirect('enrollment_list')
    return render(request, 'students/confirm_delete.html', {'object': enrollment, 'type': 'Enrollment'})


# ─── Attendance ───────────────────────────────────────────────────────────────

@login_required
def attendance_list(request):
    attendances = Attendance.objects.select_related('student', 'course').order_by('-date')
    paginator = Paginator(attendances, 15)
    page = request.GET.get('page')
    attendances = paginator.get_page(page)
    return render(request, 'students/attendance_list.html', {'attendances': attendances})


@login_required
def attendance_create(request):
    form = AttendanceForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Attendance recorded!')
        return redirect('attendance_list')
    return render(request, 'students/attendance_form.html', {'form': form, 'title': 'Mark Attendance'})


# ─── Grades ───────────────────────────────────────────────────────────────────

@login_required
def grade_list(request):
    grades = Grade.objects.select_related('student', 'course').order_by('-exam_date')
    paginator = Paginator(grades, 15)
    page = request.GET.get('page')
    grades = paginator.get_page(page)
    return render(request, 'students/grade_list.html', {'grades': grades})


@login_required
def grade_create(request):
    form = GradeForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Grade recorded!')
        return redirect('grade_list')
    return render(request, 'students/grade_form.html', {'form': form, 'title': 'Add Grade'})


@login_required
def grade_edit(request, pk):
    grade = get_object_or_404(Grade, pk=pk)
    form = GradeForm(request.POST or None, instance=grade)
    if form.is_valid():
        form.save()
        messages.success(request, 'Grade updated!')
        return redirect('grade_list')
    return render(request, 'students/grade_form.html', {'form': form, 'title': 'Edit Grade'})


# ─── Reports / Analytics ──────────────────────────────────────────────────────

@login_required
def reports(request):
    # Attendance stats per course
    course_attendance = Course.objects.annotate(
        total=Count('attendances'),
        present=Count('attendances', filter=Q(attendances__status='present'))
    )

    # Grade distribution
    grade_dist = Grade.objects.values('grade').annotate(count=Count('id')).order_by('grade')

    # Top students by GPA (approximate using avg grade_point)
    top_students = Student.objects.annotate(
        avg_gp=Avg('grades__grade_point')
    ).filter(avg_gp__isnull=False).order_by('-avg_gp')[:10]

    context = {
        'course_attendance': course_attendance,
        'grade_dist': grade_dist,
        'top_students': top_students,
    }
    return render(request, 'students/reports.html', context)
