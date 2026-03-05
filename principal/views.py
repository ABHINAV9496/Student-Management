from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Department, AddOnCourse
from .forms import DepartmentForm, AddOnCourseForm


# ── Department Views ─────────────────────────────────────────────────────────────

@login_required(login_url='login')
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'principal/department_list.html', {'departments': departments})


@login_required(login_url='login')
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added successfully!')
            return redirect('department_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DepartmentForm()
    return render(request, 'principal/department_form.html', {'form': form, 'title': 'Add Department'})


@login_required(login_url='login')
def department_edit(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated successfully!')
            return redirect('department_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'principal/department_form.html', {'form': form, 'title': 'Edit Department'})


@login_required(login_url='login')
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        messages.success(request, 'Department deleted successfully!')
        return redirect('department_list')
    return render(request, 'principal/department_confirm_delete.html', {'department': department})


# ── AddOnCourse Views ────────────────────────────────────────────────────────────

@login_required(login_url='login')
def course_list(request):
    courses = AddOnCourse.objects.select_related('department').all()
    return render(request, 'principal/course_list.html', {'courses': courses})


@login_required(login_url='login')
def course_add(request):
    if request.method == 'POST':
        form = AddOnCourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course added successfully!')
            return redirect('course_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = AddOnCourseForm()
    return render(request, 'principal/course_form.html', {'form': form, 'title': 'Add Course'})


@login_required(login_url='login')
def course_edit(request, pk):
    course = get_object_or_404(AddOnCourse, pk=pk)
    if request.method == 'POST':
        form = AddOnCourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully!')
            return redirect('course_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = AddOnCourseForm(instance=course)
    return render(request, 'principal/course_form.html', {'form': form, 'title': 'Edit Course'})


@login_required(login_url='login')
def course_delete(request, pk):
    course = get_object_or_404(AddOnCourse, pk=pk)
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted successfully!')
        return redirect('course_list')
    return render(request, 'principal/course_confirm_delete.html', {'course': course})