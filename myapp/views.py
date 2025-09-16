from django.contrib.auth.views import LoginView, LogoutView
from django.http import Http404
from django.shortcuts import render, redirect
from .forms import StudentSignUpForm, LearningStepForm, QuizQuestionForm ,StudentUpdateForm
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.shortcuts import redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import LearningStep, StudentAnswer


from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import render

from .forms import CustomAdminLoginForm  # make sure to import it
from .forms import CustomInstructorLoginForm
from django.contrib.auth.decorators import login_required, user_passes_test

from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from django.views import View
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.mixins import UserPassesTestMixin
from django.urls import reverse
from .models import Feedback, QuizQuestion
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect
from .models import course_name
from .forms import CourseForm
from .forms import QuizQuestionForm

from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.contrib import messages


class InstructorLoginView(LoginView):
    template_name = 'login.html'


def student_signup_view(request):
    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log in immediately after signup
            return redirect('student_login')
    else:
        form = StudentSignUpForm()

    return render(request, 'student_signup.html', {
        'form': form
    })

def user_login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.groups.filter(name='Student').exists():
                return redirect('student_homepage')
            elif user.groups.filter(name='Instructor').exists():
                return redirect('instructor_homepage')
            elif user.groups.filter(name='Admin').exists():
                return redirect('admin_homepage')
    else:
        form = AuthenticationForm()
    return render(request, 'student_login.html', {'form': form})

# 4. Logout View
def instructor_logout_view(request):
    logout(request)
    return redirect('instructor_login')

# 7. Role-based home views
@login_required
@user_passes_test(lambda u: u.groups.filter(name='Student').exists())
def student_home_view(request):
    return render(request, 'student_homepage.html')

@login_required
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def admin_home_view(request):
    return render(request, 'admin_homepage.html')


def student_logout_view(request):
    logout(request)
    return redirect('student_login')

@login_required
def student_homepage(request):
    return render(request, 'student_homepage.html', {'user': request.user})


@login_required
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def admin_homepage(request):
    return render(request, 'admin_homepage.html', {'user': request.user})

def admin_logout_view(request):
    logout(request)
    return redirect('main_homepage')



from django.db.models import Q
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test, login_required
from django.shortcuts import render


#updated for valdtion
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect

#updated for valdtion
def admin_login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    form.fields['username'].label = "Email"
    form.fields['username'].widget.attrs.update({'placeholder': 'Enter your email'})
    form.fields['password'].widget.attrs.update({'placeholder': 'Enter your password'})

    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.groups.filter(name='Admin').exists():
            login(request, user)
            return redirect('admin_homepage')
        else:
            form.add_error(None, 'You are not authorized as an admin.')

    return render(request, 'admin_login.html',{'form':form})


@login_required
@user_passes_test(lambda u: u.groups.filter(name='Instructor').exists())
def instructor_homepage(request):
    return render(request, 'instructor_homepage.html', {'user': request.user})

#updated for valdtion
from .forms import CustomInstructorLoginForm

def instructor_login_view(request):
    form = CustomInstructorLoginForm(request, data=request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()

            if not user.groups.filter(name='Instructor').exists():
                form.add_error(None, 'You are not authorized as an instructor.')
            else:
                login(request, user)
                return redirect('instructor_homepage')

    return render(request, 'instructor_login.html',{'form':form})
def main_homepage(request):
    return render(request, 'main_homepage.html')


#added work quizes
from django.contrib.auth.decorators import login_required, user_passes_test

def is_instructor(user):
    return user.groups.filter(name='Instructor').exists()

def is_student(user):
    return user.groups.filter(name='Student').exists()
###############################
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import LearningUnit, LearningStep, StudentAnswer
from .serializers import LearningUnitSerializer, StudentAnswerSerializer
from django.shortcuts import get_object_or_404

# 1️⃣ Get all Learning Units
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_learning_units(request):
    units = LearningUnit.objects.all()
    serializer = LearningUnitSerializer(units, many=True)
    return Response(serializer.data)

# 2️⃣ Get a specific Learning Unit + its Steps
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_learning_unit(request, unit_id):
    unit = get_object_or_404(LearningUnit, id=unit_id)
    serializer = LearningUnitSerializer(unit)
    return Response(serializer.data)

# 3️⃣ Submit a student's answer
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_answer(request):
    step_id = request.data.get('step')
    student_answer_text = request.data.get('answer')

    step = get_object_or_404(LearningStep, id=step_id)
    correct = False

    # Check if student's answer is correct
    if step.step_type in ['MCQ', 'TRUE_FALSE', 'FILL_BLANK', 'SHORT_ANSWER']:
        correct = str(step.correct_answer).strip().lower() == str(student_answer_text).strip().lower()

    student_answer = StudentAnswer.objects.create(
        student=request.user,
        step=step,
        answer=student_answer_text,
        is_correct=correct
    )

    serializer = StudentAnswerSerializer(student_answer)
    return Response(serializer.data)

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import LearningUnit
from .serializers import LearningUnitSerializer

@api_view(['POST', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def manage_learning_unit(request, unit_id=None):
    if request.method == 'POST':
        serializer = LearningUnitSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    unit = get_object_or_404(LearningUnit, id=unit_id)

    if request.method == 'PUT':
        serializer = LearningUnitSerializer(unit, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        unit.delete()
        return Response({'message': 'Unit deleted'}, status=status.HTTP_204_NO_CONTENT)



from django.shortcuts import render, redirect
from .models import LearningUnit
from django.contrib.auth.decorators import login_required
from .forms import LearningUnitForm  # We'll create this next

@login_required
def view_units(request):
    units = LearningUnit.objects.filter(created_by=request.user)
    return render(request, 'instructor/view_units.html', {'units': units})

@login_required
def add_unit(request):
    course_id = request.GET.get('course_id')  # May be None

    if request.method == 'POST':
        form = LearningUnitForm(request.POST)
        if form.is_valid():
            unit = form.save(commit=False)
            unit.created_by = request.user
            unit.save()

            if course_id:
                try:
                    int(course_id)  # Validate it's a valid number
                    return redirect(f"/instructor/units/{unit.id}/add-step/?course_id={course_id}")
                except ValueError:
                    pass  # fall through to default

            # fallback if course_id is not provided or invalid
            return redirect(f"/instructor/units/{unit.id}/add-step/")
    else:
        form = LearningUnitForm()

    return render(request, 'instructor/add_unit.html', {'form': form})




@login_required
def edit_unit(request, unit_id):
    unit = LearningUnit.objects.get(id=unit_id)
    steps = unit.steps.all()  # ✅ This uses the related_name='steps' in your model

    if request.method == 'POST':
        form = LearningUnitForm(request.POST, instance=unit)
        if form.is_valid():
            form.save()
            return redirect('view_units')
    else:
        form = LearningUnitForm(instance=unit)

    return render(request, 'instructor/edit_unit.html', {
        'form': form,
        'unit': unit,
        'steps': steps
    })


@login_required
def delete_unit(request, unit_id):
    unit = LearningUnit.objects.get(id=unit_id)
    unit.delete()
    return redirect('view_units')

@user_passes_test(is_instructor)
def add_step(request, unit_id):
    unit = get_object_or_404(LearningUnit, id=unit_id)
    course_id = request.GET.get('course_id') or request.POST.get('course_id')

    # ✅ Validate course_id
    try:
        course_id = int(course_id)
    except (TypeError, ValueError):
        course_id = None

    if request.method == 'POST':
        form = LearningStepForm(request.POST)
        if form.is_valid():
            step = form.save(commit=False)
            step.unit = unit
            step.save()

            if course_id:
                return redirect(f'/instructor/units/{unit.id}/add-step/?course_id={course_id}')
            return redirect('add_step', unit_id=unit.id)
    else:
        form = LearningStepForm()

    return render(request, 'instructor/add_step.html', {
        'form': form,
        'unit': unit,
        'course_id': course_id,
    })


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import LearningUnit
from .forms import LearningUnitForm

@login_required
def instructor_units_view(request):
    if not request.user.groups.filter(name='Instructor').exists():
        return redirect('login')  # or show permission denied

    units = LearningUnit.objects.filter(created_by=request.user)
    return render(request, 'instructor/units_list.html', {'units': units})
@login_required
def edit_step(request, step_id):
    step = get_object_or_404(LearningStep, id=step_id)
    if request.method == 'POST':
        form = LearningStepForm(request.POST, instance=step)
        if form.is_valid():
            form.save()
            return redirect('edit_unit', unit_id=step.unit.id)
    else:
        form = LearningStepForm(instance=step)
    return render(request, 'instructor/edit_step.html', {'form': form, 'step': step})


from django.shortcuts import render, get_object_or_404
from .models import LearningUnit

# @login_required
# def view_steps(request, unit_id):
#     unit = get_object_or_404(LearningUnit, id=unit_id)
#     steps = unit.steps.all()
#
#     return render(request, 'instructor/view_steps.html', {
#         'unit': unit,
#         'steps': steps
#     })
#
#
# @login_required
# def view_steps(request, unit_id):
#     unit = get_object_or_404(LearningUnit, id=unit_id, created_by=request.user)
#     steps = unit.steps.all()
#     return render(request, 'instructor/view_steps.html', {
#         'unit': unit,
#         'steps': steps
#     })

from django.contrib.auth.models import Group




@login_required
def view_steps(request, unit_id):
    try:
        # Instructor sees only their own units
        if request.user.groups.filter(name='Instructor').exists():
            unit = get_object_or_404(LearningUnit, id=unit_id, created_by=request.user)
        else:
            # Students/Admins can view any existing unit
            unit = get_object_or_404(LearningUnit, id=unit_id)
    except LearningUnit.DoesNotExist:
        raise Http404("Unit not found")

    steps = unit.steps.all()

    # Use different templates if needed
    if request.user.groups.filter(name='Instructor').exists():
        template = 'instructor/view_steps.html'
    else:
        template = 'student/view_steps.html'

    return render(request, template, {
        'unit': unit,
        'steps': steps
    })



from django.shortcuts import render, get_object_or_404
from .models import course_name

def courses_overview(request):
    courses = course_name.objects.all()
    return render(request, 'courses_overview.html', {'courses': courses})

def course_detail(request, course_id):
    course = get_object_or_404(course_name, id=course_id)
    modules = course.modules.all().order_by('order')

    # Only compute this in Python — NOT in the template!
    is_instructor = (
        request.user.is_authenticated and
        request.user.groups.filter(name='Instructor').exists()
    )

    return render(request, 'course_detail.html', {
        'course': course,
        'modules': modules,
        'is_instructor': is_instructor  # ← pass it here!
    })

from .models import CourseModule

def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(CourseModule, id=lesson_id)
    return render(request, 'lesson_detail.html', {'lesson': lesson})



from django.shortcuts import render
from .models import course_name


from django.shortcuts import render, get_object_or_404, redirect
from .models import course_name
from .forms import CourseForm

def edit_course(request, course_id):
    course = get_object_or_404(course_name, id=course_id)

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)

        if form.is_valid():
            course_obj = form.save(commit=False)

            # 🔥 Handle image clearing AFTER form is valid and before save
            if 'image-clear' in request.POST:
                course_obj.image.delete(save=False)
                course_obj.image = None

            course_obj.save()
            return redirect('course_detail', course_id=course.id)
    else:
        form = CourseForm(instance=course)

    return render(request, 'edit_course.html', {'form': form, 'course': course})


def delete_course(request, course_id):
    course = get_object_or_404(course_name, id=course_id)
    if request.method == 'POST':
        course.delete()
        return redirect('courses_overview')  # or your course list view

    return render(request, 'delete_course.html', {'course': course})


def course_list(request):
    courses = course_name.objects.all()
    return render(request, 'course_list.html', {'courses': courses})

def is_instructor(user):
    return user.groups.filter(name='Instructor').exists()

@login_required
@user_passes_test(is_instructor)
def create_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)  # ⬅️ added request.FILES
        if form.is_valid():
            course = form.save(commit=False)
            course.created_by = request.user
            course.save()
            return redirect('add_lesson_to_course', course_id=course.id)
    else:
        form = CourseForm()
    return render(request, 'create_course.html', {'form': form})


from django.db.models import Q
from .models import course_name
from django.contrib.auth.decorators import login_required

@login_required
def search_courses(request):
    query = request.GET.get('q')
    results = []
    if query:
        results = course_name.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(course_type__icontains=query)
        )
    return render(request, 'search_results.html', {'courses': results, 'query': query})


from .models import CourseModule
from .forms import LessonForm
from django.contrib.auth.decorators import login_required, user_passes_test

@user_passes_test(is_instructor)
def add_lesson(request, course_id):
    course = get_object_or_404(course_name, pk=course_id)

    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            return redirect('course_detail', course_id=course.id)
        else:
            print(" Invalid form:", form.errors)
    else:
        form = LessonForm(initial={'course': course})

    form.fields['learning_unit'].queryset = LearningUnit.objects.filter(created_by=request.user)

    return render(request, 'add_lesson.html', {'form': form, 'course': course})



@user_passes_test(is_instructor)
def edit_lesson(request, lesson_id):
    lesson = get_object_or_404(CourseModule, id=lesson_id)
    next_url = request.GET.get('next') or request.POST.get('next')  # Get next from GET or POST

    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            return redirect(next_url or 'instructor_homepage')  # 👈 go back if available
    else:
        form = LessonForm(instance=lesson)

    return render(request, 'edit_lesson.html', {
        'form': form,
        'lesson': lesson,
        'next': next_url
    })


@user_passes_test(is_instructor)
def delete_lesson(request, lesson_id):
    lesson = get_object_or_404(CourseModule, id=lesson_id)
    next_url = request.GET.get('next', '/instructor/homepage/')

    if request.method == 'POST':
        lesson.delete()
        return redirect(next_url)

    return render(request, 'confirm_delete_lesson.html', {
        'lesson': lesson,
        'next': next_url
    })

    if query:
        results = User.objects.filter(
            Q(groups__name='Student'),
            Q(username__icontains=query) | Q(email__icontains=query)
        ).distinct()

    return render(request, 'search_students.html', {
        'query': query,
        'results': results
    })

from .models import course_name, CourseModule
from django.shortcuts import render, get_object_or_404

def course_lessons(request, course_id):
    course = get_object_or_404(course_name, id=course_id)
    modules = course.modules.all().order_by('order')  # related_name='modules'
    return render(request, 'course_lessons.html', {
        'course': course,
        'modules': modules
    })

from .models import course_name

@login_required
@user_passes_test(lambda u: u.groups.filter(name='Instructor').exists())
def instructor_homepage(request):
    courses = course_name.objects.all()  # ✅ Get courses
    return render(request, 'instructor_homepage.html', {'user': request.user, 'courses': courses})



@login_required
@user_passes_test(is_instructor)
def add_lesson_to_course(request, course_id):
    course = get_object_or_404(course_name, id=course_id)
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            return redirect('add_lesson_to_course', course_id=course_id)
    else:
        form = LessonForm(initial={'course': course})
    return render(request, 'add_lesson_to_course.html', {'form': form, 'course': course})

from django.contrib.auth.decorators import login_required
from .models import course_name

@login_required
def student_course_list(request):
    query = request.GET.get('filter', '')
    if query:
        courses = course_name.objects.filter(title__icontains=query)
    else:
        courses = course_name.objects.all()

    return render(request, 'student/course_list.html', {'courses': courses, 'filter': query})



@login_required
@user_passes_test(is_instructor)
def add_quiz_question(request, module_id):
    module = get_object_or_404(CourseModule, id=module_id)
    if request.method == 'POST':
        form = QuizQuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.module = module
            question.save()
            return redirect('view_quiz_questions', module_id=module_id)
    else:
        form = QuizQuestionForm()
    return render(request, 'add_quiz_question.html', {'form': form, 'module': module})

@login_required
@user_passes_test(is_instructor)
def view_quiz_questions(request, module_id):
    module = get_object_or_404(CourseModule, id=module_id)
    questions = module.questions.all()
    return render(request, 'view_quiz_questions.html', {'module': module, 'questions': questions})


@login_required
@user_passes_test(is_instructor)
def delete_quiz_question(request, question_id):
    question = get_object_or_404(QuizQuestion, id=question_id)
    module_id = question.module.id
    question.delete()
    return redirect('view_quiz_questions', module_id=module_id)


from django.contrib.auth.models import User
from django.db.models import Q

@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def student_management_view(request):
    query = request.GET.get('q', '')
    students = User.objects.filter(groups__name='Student')
    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )

    return render(request, 'admin_user_list.html', {
        'students': students,
        'query': query
    })

@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def delete_student(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.groups.filter(name='Student').exists():
        user.delete()
    return redirect('student_management')

@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def admin_add_student_view(request):
    form = StudentSignUpForm()

    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student added successfully.")
            return redirect('student_management')

    return render(request, 'admin_add_student.html', {'form': form})



from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from .forms import InstructorSignUpForm
@login_required
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def instructor_management_view(request):
    instructors = User.objects.filter(groups__name='Instructor')
    form = InstructorSignUpForm()

    if request.method == 'POST':
        form = InstructorSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect('instructor_management')

    return render(request, 'admin_instructor_list.html', {
        'instructors': instructors,
        'form': form
    })
from .forms import InstructorSignUpForm
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def admin_add_instructor_view(request):
    if request.method == 'POST':
        form = InstructorSignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Instructor added successfully.")
            return redirect('instructor_management')
    else:
        form = InstructorSignUpForm()
    return render(request, 'admin_add_instructor.html', {'form': form})

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test

@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def delete_instructor(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.groups.filter(name='Instructor').exists():
        user.delete()
    return redirect('instructor_management')


# views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import FeedbackForm

@login_required
def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.student = request.user
            feedback.save()
            return redirect('feedback_thank_you')  # Redirect to a thank you page or home
    else:
        form = FeedbackForm()
    return render(request, 'feedback/submit_feedback.html', {'form': form})

def feedback_thank_you(request):
    return render(request, 'feedback/thank_you.html')


# views.py
from .models import Feedback

@login_required
def view_feedbacks(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')
    return render(request, 'feedback/list.html', {'feedbacks': feedbacks})

@login_required
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists())
def search_students(request):
    query = request.GET.get('q')
    results = []


from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required

from django.contrib.auth.decorators import user_passes_test
def is_admin_or_instructor(user):
    return user.groups.filter(name__in=['Admin', 'Instructor']).exists()

@login_required
@user_passes_test(is_admin_or_instructor)
def all_feedbacks(request):
    feedbacks = Feedback.objects.select_related('student').all().order_by('-created_at')
    return render(request, 'feedback/all_feedbacks.html', {
        'feedbacks': feedbacks,
        'is_admin': request.user.is_staff
    })

from django.contrib.auth.decorators import login_required, user_passes_test
from .models import course_name

def is_student(user):
    return user.groups.filter(name='Student').exists()

@login_required
@user_passes_test(is_student)
def student_course_gallery(request):
    courses = course_name.objects.all()
    return render(request, 'student/student_courses_with_images.html', {'courses': courses})
from django.shortcuts import get_object_or_404

def feedback_detail(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    return render(request, 'feedback/feedback_detail.html', {'feedback': feedback})

def is_student(user):
    return user.groups.filter(name='Student').exists()

def Admin_feedback_details(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    return render(request, 'feedback/Admin_feedback_details.html', {'feedback': feedback})


from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Feedback

from django.contrib.auth.decorators import login_required, user_passes_test

@login_required
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists() or u.is_superuser)
def admin_feedbacks(request):
    feedbacks = Feedback.objects.select_related('student').all().order_by('-created_at')
    return render(request, 'feedback/admin_feedbacks.html', {'feedbacks': feedbacks})

@login_required
@user_passes_test(lambda u: u.groups.filter(name='Admin').exists() or u.is_superuser)
def delete_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    feedback.delete()
    return redirect('admin_feedbacks')


from django.contrib.auth.decorators import login_required, user_passes_test



from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render

from django.contrib.auth.forms import PasswordResetForm
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.models import User

def reset_password_view(request):
    form = PasswordResetForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            email = form.cleaned_data['email']
            if not User.objects.filter(email=email).exists():
                messages.error(request, "This email is not registered.")
                form = PasswordResetForm()  # ← نعيد تهيئة النموذج حتى يمسح القيمة
            else:
                form.save(
                    request=request,
                    use_https=False,
                    email_template_name='registration/reset_email.html',
                )
                messages.success(request, "A reset link has been sent to your email.")
                form = PasswordResetForm()  # ← أيضاً إعادة تهيئة النموذج بعد النجاح

    return render(request, 'registration/reset_password.html', {'form': form})

from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.forms import SetPasswordForm
from django.shortcuts import render
from django.contrib import messages
def reset_confirm_view(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError, OverflowError):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "password has been changed sucssfuly")
        else:
            form = SetPasswordForm(user)
        return render(request, 'registration/reset_confirm.html', {'form': form})
    else:
        messages.error(request, "the link has been expired")

        return render(request, 'registration/reset_confirm_invalid.html')



#add intractive

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import LearningUnit, LearningStep, StudentAnswer
from .serializers import LearningStepSerializer

# Get quiz steps for a unit
class LearningUnitStepsView(APIView):
    def get(self, request, unit_id):
        unit = get_object_or_404(LearningUnit, id=unit_id)
        steps = unit.steps.order_by('order')
        serializer = LearningStepSerializer(steps, many=True)
        return Response(serializer.data)

# Submit an answer


class SubmitAnswerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        step_id = request.data.get("step_id")
        student_input = request.data.get("answer", "").strip()
        step = get_object_or_404(LearningStep, id=step_id)

        options = step.options or []
        correct_answer_text = (step.correct_answer or "").strip().lower()

        # Handle answer checking
        if step.step_type in ['MCQ', 'TRUE_FALSE']:
            is_correct = student_input.strip().lower() == correct_answer_text
        else:
            is_correct = student_input.strip().lower() == correct_answer_text

        # Save student answer
        StudentAnswer.objects.create(
            student=request.user,
            step=step,
            answer=student_input,
            is_correct=is_correct
        )

        return Response({
            "is_correct": is_correct,
            "hint": step.hint if (not is_correct and step.hint) else None
        })


from django.shortcuts import render

def student_quiz_view(request, unit_id):
    return render(request, 'learning/quiz.html', {'unit_id': unit_id})
from .models import LearningUnit

def quiz_list_view(request):
    units = LearningUnit.objects.all()
    return render(request, 'learning/quiz_list.html', {'units': units})

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import LearningUnit, StudentAnswer, LearningStep

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_student_progress(request, unit_id):
    unit = LearningUnit.objects.get(id=unit_id)
    total_steps = unit.steps.count()
    correct_answers = StudentAnswer.objects.filter(
        student=request.user,
        step__unit=unit,
        is_correct=True
    ).values_list('step', flat=True).distinct().count()

    progress = round((correct_answers / total_steps) * 100) if total_steps > 0 else 0

    return Response({
        'unit_title': unit.title,
        'total_steps': total_steps,
        'correct_answers': correct_answers,
        'progress_percent': progress
    })
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import LearningUnit, StudentAnswer


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import LearningUnit, StudentAnswer

@login_required
def student_progress_view(request, unit_id):
    unit = get_object_or_404(LearningUnit, id=unit_id)
    steps = unit.steps.all()
    total_steps = steps.count()

    # Count correct answers for this student
    completed = StudentAnswer.objects.filter(
        step__in=steps,
        student=request.user,
        is_correct=True
    ).distinct().count()  # distinct avoids double-counting in case of retries

    # Calculate percentage
    progress_percent = int((completed / total_steps) * 100) if total_steps > 0 else 0

    # 🔥 Pass only unit_id; progress.html will fetch other data via JS
    return render(request, 'learning/progress.html', {
        'unit_id': unit.id  # This ensures it's always passed correctly
    })


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import LearningUnit, StudentAnswer

@login_required
def student_all_progress_view(request):
    user = request.user
    units = LearningUnit.objects.all()

    progress_data = []

    for unit in units:
        steps = unit.steps.all()
        total = steps.count()
        correct = StudentAnswer.objects.filter(
            student=user,
            step__in=steps,
            is_correct=True
        ).distinct().count()

        percent = int((correct / total) * 100) if total > 0 else 0

        progress_data.append({
            'title': unit.title,
            'correct': correct,
            'total': total,
            'percent': percent
        })

    return render(request, 'learning/progress.html', {'progress_data': progress_data})

def update_student(request, student_id):
    student = get_object_or_404(User, id=student_id)

    if request.method == 'POST':
        form = StudentUpdateForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('admin_user_list')  # Replace with your actual view name
    else:
        form = StudentUpdateForm(instance=student)

    return render(request, 'update_student.html', {'form': form, 'student': student})


from django.shortcuts import render, get_object_or_404
from .models import course_name, CourseModule


def course_detail_student(request, course_id):
    course = get_object_or_404(course_name, id=course_id)
    modules = CourseModule.objects.filter(course=course).order_by('order')

    context = {
        'course': course,
        'modules': modules,
    }
    return render(request, 'course_detail_student.html', context)


def lesson_detail_student(request, lesson_id):
    lesson = get_object_or_404(CourseModule, id=lesson_id)

    # هنا ممكن تضيف تحقق إضافي لو تحب
    return render(request, 'lesson_detail_student.html', {
        'lesson': lesson,
    })
from django.shortcuts import render

