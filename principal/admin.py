from django.contrib import admin
from .models import Department, AddOnCourse


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display  = ['dept_name', 'dept_code', 'created_at']
    search_fields = ['dept_name', 'dept_code']


@admin.register(AddOnCourse)
class AddOnCourseAdmin(admin.ModelAdmin):
    list_display  = ['course_name', 'course_code', 'department', 'price', 'created_at']
    search_fields = ['course_name', 'course_code']
    list_filter   = ['department']