from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Student, StudentCourse


@admin.register(Student)
class StudentAdmin(UserAdmin):
    list_display  = ['std_reg_no', 'first_name', 'last_name', 'email', 'std_dept', 'role', 'date_joined']
    search_fields = ['std_reg_no', 'email', 'first_name', 'last_name']
    list_filter   = ['role', 'std_dept']

    fieldsets = UserAdmin.fieldsets + (
        ('Student Info', {
            'fields': ('role', 'std_reg_no', 'std_dept', 'std_year_of_admission', 'std_phone_no', 'std_age', 'std_pic')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Student Info', {
            'fields': ('email', 'role', 'std_reg_no', 'std_dept', 'std_year_of_admission', 'std_phone_no', 'std_age', 'std_pic')
        }),
    )


@admin.register(StudentCourse)
class StudentCourseAdmin(admin.ModelAdmin):
    list_display  = ['student', 'course', 'status', 'purchased_at']
    list_filter   = ['status']
    search_fields = ['student__email', 'course__course_name']
    # ✅ Principal can approve/reject from here
    list_editable = ['status']