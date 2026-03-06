from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import date


def current_year():
    return date.today().year


class Student(AbstractUser):

    USER_ROLES = (
        ('STUDENT',   'Student'),
        ('PRINCIPAL', 'Principal'),
        ('ADMIN',     'Admin'),       # ✅ added
    )

    role = models.CharField(
        max_length=20,
        choices=USER_ROLES,
        default='STUDENT'
    )

    # ✅ blank=True so superuser creation doesn't require them
    first_name = models.CharField(max_length=30,  blank=True)
    last_name  = models.CharField(max_length=150, blank=True)
    email      = models.EmailField(unique=True, blank=False)

    std_reg_no = models.CharField(
        max_length=12,
        unique=True,
        null=True,
        blank=True    # ✅ not required for superuser
    )
    std_age      = models.IntegerField(null=True, blank=True)
    std_pic      = models.ImageField(upload_to='student_pic/', null=True, blank=True)
    std_dept     = models.ForeignKey(
        'principal.Department',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='students'
    )
    std_year_of_admission = models.IntegerField(default=current_year)
    std_phone_no = models.CharField(max_length=15, null=True, blank=True)

    purchased_courses = models.ManyToManyField(
        'principal.AddOnCourse',
        blank=True,
        related_name='students',
        through='StudentCourse'
    )

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['username']   # ✅ only username — no first/last/reg_no

    class Meta:
        swappable           = 'AUTH_USER_MODEL'
        verbose_name        = 'Student'
        verbose_name_plural = 'Students'
        ordering            = ['first_name', 'last_name']

    def __str__(self):
        return f"{self.email} ({self.role})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_student(self):
        return self.role == 'STUDENT'

    @property
    def is_principal(self):
        return self.role == 'PRINCIPAL'

    def save(self, *args, **kwargs):
        # ✅ Auto set role to ADMIN for superusers
        if self.is_superuser:
            self.role = 'ADMIN'
        super().save(*args, **kwargs)


class StudentCourse(models.Model):

    PURCHASE_STATUS = (
        ('PENDING',  'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )

    student = models.ForeignKey(
        'student.Student',
        on_delete=models.CASCADE,
        related_name='course_purchases'
    )
    course = models.ForeignKey(
        'principal.AddOnCourse',
        on_delete=models.CASCADE,
        related_name='student_purchases'
    )
    status       = models.CharField(max_length=20, choices=PURCHASE_STATUS, default='PENDING')
    purchased_at = models.DateTimeField(auto_now_add=True)
    approved_at  = models.DateTimeField(null=True, blank=True)
    rejected_at  = models.DateTimeField(null=True, blank=True)
    notes        = models.TextField(null=True, blank=True)

    class Meta:
        unique_together     = ('student', 'course')
        ordering            = ['-purchased_at']
        verbose_name        = 'Student Course'
        verbose_name_plural = 'Student Courses'

    def __str__(self):
        return f"{self.student.email} - {self.course.course_name} ({self.status})"

    def approve(self):
        from django.utils import timezone
        self.status      = 'APPROVED'
        self.approved_at = timezone.now()
        self.save()

    def reject(self, notes=None):
        from django.utils import timezone
        self.status      = 'REJECTED'
        self.rejected_at = timezone.now()
        if notes:
            self.notes = notes
        self.save()