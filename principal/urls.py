from django.urls import path
from . import views

urlpatterns = [
    # Department URLs
    path('departments/',              views.department_list,   name='department_list'),
    path('departments/add/',          views.department_add,    name='department_add'),
    path('departments/edit/<int:pk>/',views.department_edit,   name='department_edit'),
    path('departments/delete/<int:pk>/',views.department_delete, name='department_delete'),

    # Course URLs
    path('courses/',                  views.course_list,       name='course_list'),
    path('courses/add/',              views.course_add,        name='course_add'),
    path('courses/edit/<int:pk>/',    views.course_edit,       name='course_edit'),
    path('courses/delete/<int:pk>/',  views.course_delete,     name='course_delete'),
]