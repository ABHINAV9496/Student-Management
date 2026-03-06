from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Student


class StudentRegistrationForm(UserCreationForm):

    first_name = forms.CharField(
        max_length=30, required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter first name'})
    )
    last_name = forms.CharField(
        max_length=150, required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter last name'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'Use your institutional email address'})
    )
    age = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Enter age'})
    )
    std_reg_no = forms.CharField(
        max_length=12, required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Your unique student ID'})
    )
    std_dept = forms.ModelChoiceField(
        queryset=None,
        empty_label='-- Select Department --',
        required=False,
    )
    std_year_of_admission = forms.IntegerField(
        widget=forms.NumberInput()
    )
    std_phone_no = forms.CharField(
        max_length=15, required=False,
        widget=forms.TextInput(attrs={'placeholder': '10-digit mobile'})
    )
    std_pic  = forms.ImageField(required=False)
    terms    = forms.BooleanField(required=True)
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Minimum 8 characters'})
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat password'})
    )

    class Meta:
        model  = Student
        fields = [
            'first_name', 'last_name', 'email', 'age',
            'std_reg_no', 'std_dept', 'std_year_of_admission',
            'std_phone_no', 'std_pic', 'password1', 'password2'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from principal.models import Department
        self.fields['std_dept'].queryset = Department.objects.all()
        from datetime import date
        self.fields['std_year_of_admission'].initial = date.today().year

    def save(self, commit=True):
        user          = super().save(commit=False)
        user.username = self.cleaned_data['std_reg_no']  # username = reg_no
        user.email    = self.cleaned_data['email']
        user.std_age  = self.cleaned_data.get('age')
        user.role     = 'STUDENT'                        # always STUDENT
        if commit:
            user.save()
            self.save_m2m()
        return user


class StudentProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'placeholder': 'Enter first name'})
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Enter last name'})
    )
    std_phone_no = forms.CharField(
        max_length=15, required=False,
        widget=forms.TextInput(attrs={'placeholder': '10-digit mobile'})
    )
    age = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Enter age'})
    )
    std_pic = forms.ImageField(required=False)

    class Meta:
        model  = Student
        fields = ['first_name', 'last_name', 'std_phone_no', 'age', 'std_pic']

    def save(self, commit=True):
        user         = super().save(commit=False)
        user.std_age = self.cleaned_data.get('age')
        if commit:
            user.save()
        return user