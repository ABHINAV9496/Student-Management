from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import date


# ─── Helper for dynamic year default ───────────────────────────────────────────
def current_year():
    return date.today().year


# ─── Department choices (fallback if ForeignKey not yet migrated) ───────────────
class Student(AbstractUser):

    USER_ROLES = (
        ('STUDENT', 'Student'),
        ('PRINCIPAL', 'Principal'),
    )

    # ── Role ────────────────────────────────────────────────────────────────────
    role = models.CharField(
        max_length=20,
        choices=USER_ROLES,
        default='STUDENT'
    )

    # ── Override AbstractUser fields (make required) ─────────────────────────────
    first_name = models.CharField(max_length=30, blank=False)
    last_name  = models.CharField(max_length=150, blank=False)
    email      = models.EmailField(unique=True, blank=False)

    # ── Student-specific fields ──────────────────────────────────────────────────
    std_reg_no = models.CharField(
        max_length=12,
        unique=True,
        blank=False
    )
    std_age = models.IntegerField(
        null=True,
        blank=True
    )
    std_pic = models.ImageField(
        upload_to='student_pic/',
        null=True,
        blank=True
    )
    std_dept = models.ForeignKey(
        'principal.Department',
        on_delete=models.SET_NULL,   # ✅ Changed: don't delete student if dept is removed
        null=True,
        blank=True,
        related_name='students'
    )
    std_year_of_admission = models.IntegerField(
        default=current_year         # ✅ Fixed: callable so it evaluates dynamically
    )
    std_phone_no = models.CharField(
        max_length=10,
        null=True,
        blank=True
    )

    # ── Courses (M2M via StudentCourse) ──────────────────────────────────────────
    purchased_courses = models.ManyToManyField(
        'principal.AddOnCourse',
        blank=True,
        related_name='students',
        through='StudentCourse'
    )

    # ── Use email as login credential instead of username ────────────────────────
    USERNAME_FIELD  = 'email'        # ✅ Added: login with email
    REQUIRED_FIELDS = [              # ✅ Added: required when creating superuser
        'username',
        'first_name',
        'last_name',
        'std_reg_no',
    ]

    class Meta:
        verbose_name        = 'Student'
        verbose_name_plural = 'Students'
        ordering            = ['first_name', 'last_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.std_reg_no} ({self.role})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_student(self):
        return self.role == 'STUDENT'

    @property
    def is_principal(self):
        return self.role == 'PRINCIPAL'


# ─── StudentCourse (Through model) ─────────────────────────────────────────────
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
    status = models.CharField(
        max_length=20,
        choices=PURCHASE_STATUS,
        default='PENDING'
    )
    purchased_at = models.DateTimeField(auto_now_add=True)
    approved_at  = models.DateTimeField(null=True, blank=True)
    rejected_at  = models.DateTimeField(null=True, blank=True)   # ✅ Added: track rejection time
    notes        = models.TextField(null=True, blank=True)        # ✅ Added: rejection/approval notes

    class Meta:
        unique_together = ('student', 'course')
        ordering        = ['-purchased_at']
        verbose_name        = 'Student Course'
        verbose_name_plural = 'Student Courses'

    def __str__(self):
        return f"{self.student.std_reg_no} - {self.course.course_name} ({self.status})"

    def approve(self):
        """Helper method to approve a course purchase."""
        from django.utils import timezone
        self.status      = 'APPROVED'
        self.approved_at = timezone.now()
        self.save()

    def reject(self, notes=None):
        """Helper method to reject a course purchase."""
        from django.utils import timezone
        self.status      = 'REJECTED'
        self.rejected_at = timezone.now()
        if notes:
            self.notes = notes
        self.save()