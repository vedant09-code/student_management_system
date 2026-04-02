from django.contrib import admin
from .models import Student, Course, Department, Enrollment, Attendance, Grade


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'created_at']
    search_fields = ['name', 'code']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'department', 'credits', 'instructor']
    list_filter = ['department']
    search_fields = ['name', 'code', 'instructor']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'get_full_name', 'email', 'department', 'status', 'admission_date']
    list_filter = ['status', 'department', 'gender']
    search_fields = ['student_id', 'first_name', 'last_name', 'email']
    readonly_fields = ['admission_date', 'created_at', 'updated_at']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_on', 'status']
    list_filter = ['status', 'course__department']
    search_fields = ['student__first_name', 'student__last_name', 'course__name']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'date', 'status']
    list_filter = ['status', 'date', 'course']
    search_fields = ['student__first_name', 'student__last_name']
    date_hierarchy = 'date'


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'marks_obtained', 'total_marks', 'grade', 'grade_point', 'exam_date']
    list_filter = ['grade', 'course__department']
    search_fields = ['student__first_name', 'student__last_name', 'course__name']
