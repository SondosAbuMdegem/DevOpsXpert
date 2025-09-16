from django import forms
from django.contrib.auth.models import User, Group
from django.contrib.auth.forms import AuthenticationForm
from django import forms
import re
from django.contrib.auth.models import User, Group
import re
from .models import LearningUnit
from .models import LearningStep



from django.contrib.auth import authenticate
from django import forms
from .models import course_name
# forms.py
from django import forms
from .models import Feedback


class StudentSignUpForm(forms.ModelForm):
    full_name = forms.CharField(label='Full Name')
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['full_name', 'email']

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        if len(full_name) < 5:
            raise forms.ValidationError('Full name must be at least 5 characters long.')
        return full_name

    def clean_email(self):
        email = self.cleaned_data.get('email')

        # Restrict to only @gmail.com
        if not re.match(r'^[\w\.-]+@gmail\.com$', email):
            raise forms.ValidationError('Only @gmail.com email addresses are allowed.')

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise forms.ValidationError('Password must be at least 8 characters long.')
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError('Password must contain at least one uppercase letter.')
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError('Password must contain at least one lowercase letter.')
        if not re.search(r'[0-9]', password):
            raise forms.ValidationError('Password must contain at least one digit.')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise forms.ValidationError('Password must contain at least one special character.')
        return password

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        full_name = self.cleaned_data['full_name']
        email = self.cleaned_data['email']
        user = User(
            first_name=full_name,
            email=email,
            username=email  # Username is required in Django
        )
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            student_group = Group.objects.get(name='Student')
            user.groups.add(student_group)
        return user

class CustomAdminLoginForm(AuthenticationForm):
    def _init_(self, *args, **kwargs):
        super(CustomAdminLoginForm, self)._init_(*args, **kwargs)
        self.fields['username'].label = "Email"
        self.fields['username'].widget.attrs.update({'placeholder': 'Enter your email'})
        self.fields['password'].widget.attrs.update({'placeholder': 'Enter your password'})

    error_messages = {
        'invalid_login': "Please enter a correct email and password.",
        'inactive': "This account is inactive.", }
#updated for instuctor valdtion
class CustomInstructorLoginForm(AuthenticationForm):
    def _init_(self, *args, **kwargs):
        super(CustomInstructorLoginForm, self)._init_(*args, **kwargs)
        self.fields['username'].label = "Email"
        self.fields['username'].widget.attrs.update({'placeholder': 'Enter your email'})
        self.fields['password'].widget.attrs.update({'placeholder': 'Enter your password'})

    error_messages = {
        'invalid_login': "Please enter a correct email and password.",
        'inactive': "This account is inactive.",
}


class LearningUnitForm(forms.ModelForm):
    class Meta:
        model = LearningUnit
        fields = ['title', 'course_name']



class LearningStepForm(forms.ModelForm):
    class Meta:
        model = LearningStep
        fields = ['step_type', 'content', 'options', 'correct_answer', 'hint', 'order']

class CourseForm(forms.ModelForm):
    class Meta:
        model = course_name
        fields = ['title', 'description', 'course_type', 'estimated_time', 'image']  # added 'image'

# forms.py
from .models import CourseModule

class LessonForm(forms.ModelForm):
    class Meta:
        model = CourseModule
        fields = ['course', 'title', 'theory_content', 'learning_unit', 'order']


from .models import QuizQuestion
from django import forms

class QuizQuestionForm(forms.ModelForm):
    class Meta:
        model = QuizQuestion
        fields = ['question_text', 'option_a', 'option_b', 'option_c', 'correct_option']
        widgets = {
            'question_text': forms.Textarea(attrs={'rows': 2}),
        }






class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['title', 'content']  # Include title
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Courseware Title'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Write your feedback here...'}),
        }


class StudentUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'email']


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from django import forms

class InstructorSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True  # نحدد إنه instructor
        if commit:
            user.save()
            # نضيفه لمجموعة Instructor
            group, created = Group.objects.get_or_create(name='Instructor')
            user.groups.add(group)
        return user
