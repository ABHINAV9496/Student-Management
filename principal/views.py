import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count
from functools import wraps
from .models import Department, AddOnCourse
from .forms import DepartmentForm, AddOnCourseForm
from student.models import StudentCourse
from student.email_utils import send_approval_email, send_rejection_email


# ── Principal Required Decorator ──────────────────────────────────────────────
def principal_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_superuser or request.user.role == 'PRINCIPAL'):
            return redirect('student_dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def get_pending_count():
    return StudentCourse.objects.filter(status='PENDING').count()


# ── Principal Dashboard ───────────────────────────────────────────────────────
@principal_required
def principal_dashboard(request):
    from student.models import Student

    total_students    = Student.objects.filter(role='STUDENT').count()
    total_departments = Department.objects.count()
    total_courses     = AddOnCourse.objects.count()
    pending_count     = get_pending_count()
    recent_students   = Student.objects.filter(role='STUDENT').order_by('-date_joined')[:5]

    dept_data = Department.objects.annotate(student_count=Count('students'))
    dept_chart_data = json.dumps({
        'labels': [d.dept_code for d in dept_data],
        'data':   [d.student_count for d in dept_data],
    })

    return render(request, 'principal/dashboard.html', {
        'total_students':    total_students,
        'total_departments': total_departments,
        'total_courses':     total_courses,
        'pending_count':     pending_count,
        'recent_students':   recent_students,
        'dept_chart_data':   dept_chart_data,
    })


# ── Students List ─────────────────────────────────────────────────────────────
@principal_required
def principal_students(request):
    from student.models import Student
    search   = request.GET.get('search', '')
    students = Student.objects.filter(role='STUDENT').order_by('-date_joined')
    if search:
        students = (
            students.filter(first_name__icontains=search) |
            students.filter(last_name__icontains=search)  |
            students.filter(email__icontains=search)      |
            students.filter(std_reg_no__icontains=search)
        )
    paginator = Paginator(students, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'principal/students.html', {
        'page_obj':      page_obj,
        'search':        search,
        'pending_count': get_pending_count(),
    })


# ── Approvals ─────────────────────────────────────────────────────────────────
@principal_required
def principal_approvals(request):
    status_filter  = request.GET.get('status', '')
    purchases      = StudentCourse.objects.select_related('student', 'course').order_by('-purchased_at')
    approved_count = purchases.filter(status='APPROVED').count()
    rejected_count = purchases.filter(status='REJECTED').count()

    if status_filter:
        purchases = purchases.filter(status=status_filter)

    paginator = Paginator(purchases, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'principal/approvals.html', {
        'page_obj':       page_obj,
        'status_filter':  status_filter,
        'pending_count':  get_pending_count(),
        'approved_count': approved_count,
        'rejected_count': rejected_count,
    })


# ── Approve Course ────────────────────────────────────────────────────────────
@principal_required
def approve_course(request, pk):
    purchase = get_object_or_404(StudentCourse, pk=pk)
    if request.method == 'POST':
        purchase.approve()
        send_approval_email(purchase)  # ✅ email student
        messages.success(request, f'Course "{purchase.course.course_name}" approved for {purchase.student.get_full_name()}!')
    return redirect('principal_approvals')


# ── Reject Course ─────────────────────────────────────────────────────────────
@principal_required
def reject_course(request, pk):
    purchase = get_object_or_404(StudentCourse, pk=pk)
    if request.method == 'POST':
        purchase.reject()
        send_rejection_email(purchase)  # ✅ email student
        messages.success(request, f'Course "{purchase.course.course_name}" rejected.')
    return redirect('principal_approvals')


# ── Delete Purchase ───────────────────────────────────────────────────────────
@principal_required
def delete_purchase(request, pk):
    purchase = get_object_or_404(StudentCourse, pk=pk)
    if request.method == 'POST' and purchase.status == 'REJECTED':
        purchase.delete()
        messages.success(request, 'Record removed successfully.')
    return redirect('principal_approvals')


# ── Department Views ──────────────────────────────────────────────────────────
@principal_required
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'principal/department_list.html', {
        'departments':   departments,
        'pending_count': get_pending_count(),
    })


@principal_required
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added!')
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'principal/department_form.html', {
        'form': form, 'title': 'Add Department', 'pending_count': get_pending_count()
    })


@principal_required
def department_edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=dept)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated!')
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=dept)
    return render(request, 'principal/department_form.html', {
        'form': form, 'title': 'Edit Department', 'pending_count': get_pending_count()
    })


@principal_required
def department_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        dept.delete()
        messages.success(request, 'Department deleted!')
        return redirect('department_list')
    return render(request, 'principal/department_confirm_delete.html', {
        'department': dept, 'pending_count': get_pending_count()
    })


# ── Course Views ──────────────────────────────────────────────────────────────
@principal_required
def course_list(request):
    courses = AddOnCourse.objects.select_related('department').all()
    return render(request, 'principal/course_list.html', {
        'courses': courses, 'pending_count': get_pending_count()
    })


@principal_required
def course_add(request):
    if request.method == 'POST':
        form = AddOnCourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course added!')
            return redirect('course_list')
    else:
        form = AddOnCourseForm()
    return render(request, 'principal/course_form.html', {
        'form': form, 'title': 'Add Course', 'pending_count': get_pending_count()
    })


@principal_required
def course_edit(request, pk):
    course = get_object_or_404(AddOnCourse, pk=pk)
    if request.method == 'POST':
        form = AddOnCourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated!')
            return redirect('course_list')
    else:
        form = AddOnCourseForm(instance=course)
    return render(request, 'principal/course_form.html', {
        'form': form, 'title': 'Edit Course', 'pending_count': get_pending_count()
    })


@principal_required
def course_delete(request, pk):
    course = get_object_or_404(AddOnCourse, pk=pk)
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted!')
        return redirect('course_list')
    return render(request, 'principal/course_confirm_delete.html', {
        'course': course, 'pending_count': get_pending_count()
    })