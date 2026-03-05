from django.db import models


class Department(models.Model):
    dept_name  = models.CharField(max_length=100, unique=True)
    dept_code  = models.CharField(max_length=10, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.dept_name} ({self.dept_code})"

    class Meta:
        ordering = ['dept_name']
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'


class AddOnCourse(models.Model):
    course_name = models.CharField(max_length=200)
    course_code = models.CharField(max_length=20, blank=True, null=True)
    department  = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='courses'
    )
    description = models.TextField(null=True, blank=True)
    price       = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course_name}"

    class Meta:
        ordering = ['course_name']
        verbose_name = 'Add-On Course'
        verbose_name_plural = 'Add-On Courses'