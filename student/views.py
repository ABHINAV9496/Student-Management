from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import StudentRegistrationForm


def student_register(request):
    if request.user.is_authenticated:
        return redirect('student_dashboard')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created! Please log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegistrationForm()
    return render(request, 'student/register.html', {'form': form})


def student_login(request):
    if request.user.is_authenticated:
        return redirect('student_dashboard')
    if request.method == 'POST':
        email    = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            if user.role == 'PRINCIPAL':
                return redirect('principal_dashboard')
            return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid email or password.')
    return render(request, 'student/login.html')


def student_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


@login_required(login_url='login')
def student_dashboard(request):
    return render(request, 'student/dashboard.html', {'student': request.user})

@login_required(login_url='login')
def student_profile(request):
    return render(request, 'student/profile.html', {'student': request.user})

@login_required(login_url='login')
def student_profile(request):
    return render(request, 'student/profile.html', {'student': request.user})


@login_required(login_url='login')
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
        # Pre-fill age from std_age field
        initial = {'age': student.std_age}
        form = StudentProfileEditForm(instance=student, initial=initial)

    return render(request, 'student/profile_edit.html', {'form': form, 'student': student})