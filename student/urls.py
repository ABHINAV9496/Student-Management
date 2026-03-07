from django.urls import path
from . import views

urlpatterns = [
    path('',                  views.student_login,        name='home'),
    path('login/',            views.student_login,        name='login'),
    path('logout/',           views.student_logout,       name='logout'),
    path('registration/',     views.student_register,     name='student_register'),
    path('dashboard/',        views.student_dashboard,    name='student_dashboard'),
    path('profile/',          views.student_profile,      name='student_profile'),
    path('profile/edit/',     views.student_profile_edit, name='student_profile_edit'),
    path('purchase-courses/', views.purchase_courses,     name='purchase_courses'),
]