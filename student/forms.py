from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Student


class StudentRegistrationForm(UserCreationForm):

    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Use your institutional email address'
        })
    )
    age = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    std_reg_no = forms.CharField(
        max_length=12,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your unique student ID'
        })
    )

    # ✅ FIX: Load departments dynamically from DB, not from a constant
    std_dept = forms.ModelChoiceField(
        queryset=None,                          # set in __init__
        empty_label='----------',
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    std_year_of_admission = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    std_phone_no = forms.CharField(
        max_length=10,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '10-digit mobile'
        })
    )
    std_pic = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Minimum 8 characters with letters and numbers'
        })
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    terms = forms.BooleanField(
        required=True,
        label='I agree to the Terms & Conditions and Privacy Policy'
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
        # ✅ Import here to avoid circular imports
        from principal.models import Department
        self.fields['std_dept'].queryset = Department.objects.all()

        # Set default year
        from datetime import date
        self.fields['std_year_of_admission'].initial = date.today().year

    def save(self, commit=True):
        user = super().save(commit=False)
        # Use reg_number as username (required by AbstractUser)
        user.username = self.cleaned_data['std_reg_no']
        user.email    = self.cleaned_data['email']
        user.age      = self.cleaned_data.get('age')
        user.role     = 'STUDENT'
        if commit:
            user.save()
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
        max_length=10, required=False,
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
        user = super().save(commit=False)
        user.std_age = self.cleaned_data.get('age')
        if commit:
            user.save()
        return user    