from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator
from functools import wraps
from .forms import StudentRegistrationForm
from principal.models import AddOnCourse
from .models import StudentCourse
from .email_utils import send_welcome_email, send_principal_notification


# ── Custom Decorators ─────────────────────────────────────────────────────────
def student_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.is_superuser or request.user.role == 'PRINCIPAL':
            return redirect('principal_dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Register ──────────────────────────────────────────────────────────────────
def student_register(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.role == 'PRINCIPAL':
            return redirect('principal_dashboard')
        return redirect('student_dashboard')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'STUDENT'
            user.save()
            messages.success(request, 'Account created! Please log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegistrationForm()
    return render(request, 'student/register.html', {'form': form})


# ── Login ─────────────────────────────────────────────────────────────────────
def student_login(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.role == 'PRINCIPAL':
            return redirect('principal_dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':
        email    = request.POST.get('email')
        password = request.POST.get('password')
        user     = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            if user.is_superuser or user.role == 'PRINCIPAL':
                return redirect('principal_dashboard')
            return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid email or password.')
    return render(request, 'student/login.html')


# ── Logout ────────────────────────────────────────────────────────────────────
def student_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


# ── Dashboard ─────────────────────────────────────────────────────────────────
@student_required
def student_dashboard(request):
    student = request.user

    my_courses       = StudentCourse.objects.filter(student=student).select_related('course', 'course__department')
    approved_courses = my_courses.filter(status='APPROVED')
    pending_courses  = my_courses.filter(status='PENDING')
    rejected_courses = my_courses.filter(status='REJECTED')

    approved_count = approved_courses.count()
    pending_count  = pending_courses.count()
    rejected_count = rejected_courses.count()

    total_spent = sum(sc.course.price for sc in approved_courses)

    return render(request, 'student/dashboard.html', {
        'student':          student,
        'approved_courses': approved_courses,
        'pending_courses':  pending_courses,
        'rejected_courses': rejected_courses,
        'approved_count':   approved_count,
        'pending_count':    pending_count,
        'rejected_count':   rejected_count,
        'total_spent':      total_spent,
    })


# ── Profile ───────────────────────────────────────────────────────────────────
@student_required
def student_profile(request):
    return render(request, 'student/profile.html', {'student': request.user})


# ── Profile Edit ──────────────────────────────────────────────────────────────
@student_required
def student_profile_edit(request):
    from .forms import StudentProfileEditForm
    student = request.user

    if request.method == 'POST':
        form = StudentProfileEditForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('student_profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        initial = {'age': student.std_age}
        form    = StudentProfileEditForm(instance=student, initial=initial)

    return render(request, 'student/profile_edit.html', {
        'form':    form,
        'student': student
    })


# ── Purchase Courses ──────────────────────────────────────────────────────────
@student_required
def purchase_courses(request):
    student = request.user

    if request.method == 'POST':
        course_ids = request.POST.getlist('course_ids')
        purchased  = 0
        for course_id in course_ids:
            try:
                course       = AddOnCourse.objects.get(id=course_id)
                obj, created = StudentCourse.objects.get_or_create(
                    student=student,
                    course=course,
                    defaults={'status': 'PENDING'}
                )
                if created:
                    purchased += 1
            except AddOnCourse.DoesNotExist:
                pass
        if purchased > 0:
            messages.success(request, f'{purchased} course(s) submitted for approval!')
        else:
            messages.info(request, 'You have already requested these courses.')
        return redirect('purchase_courses')

    search  = request.GET.get('search', '')
    courses = AddOnCourse.objects.select_related('department').all()
    if search:
        courses = (
            courses.filter(course_name__icontains=search) |
            courses.filter(course_code__icontains=search)
        )

    paginator   = Paginator(courses, 5)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    my_courses    = StudentCourse.objects.filter(student=student)
    approved_ids  = set(my_courses.filter(status='APPROVED').values_list('course_id', flat=True))
    pending_ids   = set(my_courses.filter(status='PENDING').values_list('course_id', flat=True))
    rejected_ids  = set(my_courses.filter(status='REJECTED').values_list('course_id', flat=True))
    purchased_ids = approved_ids | pending_ids | rejected_ids

    total_price = sum(
        sc.course.price
        for sc in my_courses.filter(status='APPROVED').select_related('course')
    )
    selected_count = my_courses.count()
    total_courses  = courses.count()

    return render(request, 'student/purchase_courses.html', {
        'page_obj':       page_obj,
        'search':         search,
        'approved_ids':   approved_ids,
        'pending_ids':    pending_ids,
        'rejected_ids':   rejected_ids,
        'purchased_ids':  purchased_ids,
        'total_price':    total_price,
        'selected_count': selected_count,
        'total_courses':  total_courses,
    })

def student_register(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.role == 'PRINCIPAL':
            return redirect('principal_dashboard')
        return redirect('student_dashboard')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user      = form.save(commit=False)
            user.role = 'STUDENT'
            user.save()
            send_welcome_email(user)           # ✅ email to student
            send_principal_notification(user)  # ✅ email to principal
            messages.success(request, '🎉 Account created! A welcome email has been sent to your inbox.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegistrationForm()
    return render(request, 'student/register.html', {'form': form})