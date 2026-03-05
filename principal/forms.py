from django import forms
from .models import Department, AddOnCourse


# ── Department Form ─────────────────────────────────────────────────────────────
class DepartmentForm(forms.ModelForm):

    dept_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Computer Science',
        })
    )
    dept_code = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. CS',
        })
    )

    class Meta:
        model  = Department
        fields = ['dept_name', 'dept_code']

    def clean_dept_name(self):
        dept_name = self.cleaned_data.get('dept_name')
        # Check uniqueness excluding current instance (for edit)
        qs = Department.objects.filter(dept_name__iexact=dept_name)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('A department with this name already exists.')
        return dept_name

    def clean_dept_code(self):
        dept_code = self.cleaned_data.get('dept_code', '').upper()
        # Check uniqueness excluding current instance (for edit)
        qs = Department.objects.filter(dept_code__iexact=dept_code)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('A department with this code already exists.')
        return dept_code


# ── AddOnCourse Form ────────────────────────────────────────────────────────────
class AddOnCourseForm(forms.ModelForm):

    course_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Machine Learning Basics',
        })
    )
    course_code = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. ML101',
        })
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        empty_label='-- Select Department --',
        required=False,
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': 'Enter course description...',
            'rows': 4,
        })
    )
    price = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        initial=0.00,
        widget=forms.NumberInput(attrs={
            'placeholder': '0.00',
            'step': '0.01',
            'min': '0',
        })
    )

    class Meta:
        model  = AddOnCourse
        fields = ['course_name', 'course_code', 'department', 'description', 'price']

    def clean_course_code(self):
        course_code = self.cleaned_data.get('course_code', '')
        if course_code:
            course_code = course_code.upper()
            # Check uniqueness excluding current instance (for edit)
            qs = AddOnCourse.objects.filter(course_code__iexact=course_code)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError('A course with this code already exists.')
        return course_code

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError('Price cannot be negative.')
        return price