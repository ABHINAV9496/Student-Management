from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/',                      views.principal_dashboard,  name='principal_dashboard'),
    path('students/',                        views.principal_students,   name='principal_students'),
    path('approvals/',                       views.principal_approvals,  name='principal_approvals'),
    path('approvals/approve/<int:pk>/',      views.approve_course,       name='approve_course'),
    path('approvals/reject/<int:pk>/',       views.reject_course,        name='reject_course'),

    path('departments/',                     views.department_list,      name='department_list'),
    path('departments/add/',                 views.department_add,       name='department_add'),
    path('departments/edit/<int:pk>/',       views.department_edit,      name='department_edit'),
    path('departments/delete/<int:pk>/',     views.department_delete,    name='department_delete'),

    path('courses/',                         views.course_list,          name='course_list'),
    path('courses/add/',                     views.course_add,           name='course_add'),
    path('courses/edit/<int:pk>/',           views.course_edit,          name='course_edit'),
    path('courses/delete/<int:pk>/',         views.course_delete,        name='course_delete'),
    path('approvals/delete/<int:pk>/',       views.delete_purchase,      name='delete_purchase'),
]