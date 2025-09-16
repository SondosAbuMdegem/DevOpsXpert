from django.test import TestCase
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.contrib.messages import get_messages
# Create your tests here.
from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from django.urls import reverse
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User, Group
from .models import course_name, CourseModule

from django.contrib.auth.models import User,Group
from myapp.models import LearningUnit, LearningStep
from django.core import mail
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator

from django.test import TestCase, Client
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from django.urls import reverse
from myapp.models import LearningUnit, LearningStep, StudentAnswer

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from myapp.models import LearningUnit, LearningStep, StudentAnswer

class LearningViewsTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='student', password='testpass123')
        self.client = APIClient()
        self.client.login(username='student', password='testpass123')
        self.client.force_authenticate(user=self.user)

        self.unit = LearningUnit.objects.create(
            title="Sample Unit", course_name="Basics", created_by=self.user
        )
        self.step_mcq = LearningStep.objects.create(
            unit=self.unit,
            step_type='MCQ',
            content='What is 2 + 2?',
            options={'A': '3', 'B': '4'},
            correct_answer='B',
            hint='Simple math',
            order=1
        )
        self.step_short = LearningStep.objects.create(
            unit=self.unit,
            step_type='SHORT_ANSWER',
            content='Color of the sky?',
            correct_answer='blue',
            order=2
        )

    def test_get_learning_unit_steps(self):
        url = f'/api/learning-unit/{self.unit.id}/steps/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

    def test_submit_correct_mcq(self):
        response = self.client.post(
            '/api/submit-answer/',
            {
                'step_id': self.step_mcq.id,
                'answer': 'B'  # ✅ Must match the correct key in options
            },
            format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_correct'])

    def test_submit_wrong_short_answer(self):
        response = self.client.post(
            '/api/submit-answer/',
            {
                'step_id': self.step_short.id,
                'answer': 'green'
            },
            format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['is_correct'])
        self.assertIn('hint', response.data)

    def test_student_progress(self):
        # Pre-fill one correct answer
        StudentAnswer.objects.create(
            student=self.user,
            step=self.step_mcq,
            answer='4',
            is_correct=True
        )
        url = f'/api/student-progress/{self.unit.id}/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['correct_answers'], 1)
        self.assertEqual(response.data['total_steps'], 2)
        self.assertEqual(response.data['progress_percent'], 50)


class ViewTests(TestCase):
    def setUp(self):
        # Create groups
        Group.objects.create(name='Student')
        Group.objects.create(name='Instructor')
        Group.objects.create(name='Admin')

        # Create users

        self.student = User.objects.create_user(username='student@example.com', email='student@example.com', password='StrongPass123!')
        self.instructor = User.objects.create_user(username='instructor@example.com', email='instructor@example.com', password='StrongPass123!')
        self.admin = User.objects.create_user(username='admin@example.com', email='admin@example.com', password='StrongPass123!')

        self.student.groups.add(Group.objects.get(name='Student'))
        self.instructor.groups.add(Group.objects.get(name='Instructor'))
        self.admin.groups.add(Group.objects.get(name='Admin'))

    def test_student_signup_page_loads(self):
        response = self.client.get(reverse('student_signup'))
        self.assertEqual(response.status_code, 200)

    def test_student_signup_success(self):
        response = self.client.post(reverse('student_signup'), {
            'full_name': 'New Student',
            'email': 'newstudent@gmail.com',  # ✅ Now allowed
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email='newstudent@gmail.com').exists())

    def test_student_login_success(self):
        response = self.client.post(reverse('student_login'), {
            'username': 'student@example.com',
            'password': 'StrongPass123!'
        })
        self.assertRedirects(response, reverse('student_homepage'))
    def test_admin_login_success(self):
        response = self.client.post(reverse('admin_login'), {
              'username': 'admin@example.com',
              'password': 'StrongPass123!'
        })
        self.assertRedirects(response, reverse('admin_homepage'))

    def test_admin_homepage_logged_in(self):
        self.client.login(username='admin@example.com', password='StrongPass123!')
        response = self.client.get(reverse('admin_homepage'))
        self.assertEqual(response.status_code,200)


    def test_main_homepage_accessible(self):
        response = self.client.get(reverse('main_homepage'))
        self.assertEqual(response.status_code, 200)

    def test_student_homepage_requires_login(self):
        response = self.client.get(reverse('student_homepage'))
        self.assertEqual(response.status_code, 302)

    def test_student_homepage_logged_in(self):
        self.client.login(username='student@example.com', password='StrongPass123!')
        response = self.client.get(reverse('student_homepage'))
        self.assertEqual(response.status_code, 200)

    def test_student_management_view(self):
        self.client.login(username='admin@example.com', password='StrongPass123!')
        response = self.client.get(reverse('student_management'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Registered Students')

    def test_admin_add_student_get(self):
        self.client.login(username='admin@example.com', password='StrongPass123!')
        response = self.client.get(reverse('admin_add_student'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Add New Student')

    def test_admin_add_student_success_redirect(self):
        self.client.login(username='admin@example.com', password='StrongPass123!')
        email = 'bayan1234@gmail.com'

        response = self.client.post(reverse('admin_add_student'), {
            'full_name': 'Bayan Test',
            'email': email,
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        if response.status_code == 200 and response.context:
            print(response.context['form'].errors)

        self.assertRedirects(response, reverse('student_management'))
        self.assertTrue(User.objects.filter(email=email).exists())

    def test_delete_student(self):
        self.client.login(username='admin@example.com', password='StrongPass123!')
        response = self.client.get(reverse('delete_student', args=[self.student.id]))
        self.assertRedirects(response, reverse('student_management'))
        self.assertFalse(User.objects.filter(id=self.student.id).exists())

    def test_instructor_management_view(self):
        self.client.login(username='admin@example.com', password='StrongPass123!')
        response = self.client.get(reverse('instructor_management'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Instructor')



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



from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required


@login_required
def all_feedbacks(request):
    feedbacks = Feedback.objects.select_related('student').all().order_by('-created_at')
    return render(request, 'feedback/all_feedbacks.html', {
        'feedbacks': feedbacks,
        'is_admin': request.user.is_staff  # or use request.user.is_superuser if needed
    })
from django.shortcuts import get_object_or_404

def feedback_detail(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    return render(request, 'feedback/feedback_detail.html', {'feedback': feedback})
def Admin_feedback_details(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    return render(request, 'feedback/Admin_feedback_details.html', {'feedback': feedback})

from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Feedback

@staff_member_required
def admin_feedbacks(request):
    feedbacks = Feedback.objects.select_related('student').all().order_by('-created_at')
    return render(request, 'feedback/admin_feedbacks.html', {'feedbacks': feedbacks})

@staff_member_required
def delete_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    feedback.delete()
    return redirect('admin_feedbacks')



#Instructor course/lesson management tests
class InstructorTests(TestCase):
    def setUp(self):
        # Create Instructor group
        instructor_group, _ = Group.objects.get_or_create(name='Instructor')
        self.instructor = User.objects.create_user(username='instructor@example.com', password='StrongPass123!')
        self.instructor.groups.add(instructor_group)
        self.client.login(username='instructor@example.com', password='StrongPass123!')

        # Create a course
        self.course = course_name.objects.create(
            title='Test Course',
            description='Test course description',
            course_type='DevOps',
            estimated_time='3 hours',
            created_by=self.instructor
        )
        self.unit = LearningUnit.objects.create(
            title='Git & Azure Repos - Introduction to Git',
            course_name=self.course.title,
            created_by=self.instructor
        )

    def test_instructor_login_success(self):
        self.client.logout()
        response = self.client.post(reverse('instructor_login'), {
            'username': 'instructor@example.com',
            'password': 'StrongPass123!'
        })
        self.assertRedirects(response, reverse('instructor_homepage'))

    def test_instructor_homepage_logged_in(self):
        response = self.client.get(reverse('instructor_homepage'))
        self.assertEqual(response.status_code, 200)


    def test_create_course(self):
        response = self.client.post(reverse('create_course'), {
            'title': 'CI/CD',
            'description': 'Test description',
            'course_type': 'Automation',
            'estimated_time': '2 hours'
        })
        self.assertEqual(response.status_code, 302)  # Or 302 if redirected
        self.assertTrue(course_name.objects.filter(title='CI/CD').exists())

    def test_course_detail_view(self):
        response = self.client.get(reverse('course_detail', args=[self.course.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.course.title)

    def test_add_lesson(self):
        response = self.client.post(reverse('add_lesson_to_course', args=[self.course.id]), {
            'course': self.course.id,
            'title': 'Lesson One',
            'theory_content': 'Some theory here',
            'learning_unit': self.unit.id,
            'order': 1
        })

        self.assertEqual(response.status_code, 302)  # or 302 if redirect
        self.assertTrue(CourseModule.objects.filter(title='Lesson One').exists())

    def test_edit_lesson(self):
        lesson = CourseModule.objects.create(
            course=self.course,
            title='Old Title',
            theory_content='Old content',
            learning_unit=None,
            order=1
        )
        response = self.client.post(reverse('edit_lesson', args=[lesson.id]), {
            'course': self.course.id,
            'title': 'Updated Title',
            'theory_content': 'Updated content',
            'learning_unit': self.unit.id,
            'order': 1
        })

        self.assertEqual(response.status_code, 302)
        lesson.refresh_from_db()
        self.assertEqual(lesson.title, 'Updated Title')

    def test_edit_lesson_redirects_to_next(self):
        lesson = CourseModule.objects.create(
            course=self.course,
            title='Old Title',
            theory_content='Old content',
            learning_unit=self.unit,
            order=1
        )
        next_url = reverse('course_detail', args=[self.course.id])
        response = self.client.post(
            reverse('edit_lesson', args=[lesson.id]) + f'?next={next_url}',
            {
                'course': self.course.id,
                'title': 'Updated via next',
                'theory_content': 'With next',
                'learning_unit': self.unit.id,
                'order': 1,
                'next': next_url
            },
            follow=True
        )
        self.assertRedirects(response, next_url)

    def test_delete_lesson(self):
        lesson = CourseModule.objects.create(
            course=self.course,
            title='Lesson To Delete',
            theory_content='Delete this',
            learning_unit=None,
            order=2
        )
        response = self.client.post(reverse('delete_lesson', args=[lesson.id]))
        self.assertEqual(response.status_code, 302)  # or 302 if redirect
        self.assertFalse(CourseModule.objects.filter(id=lesson.id).exists())

    def test_delete_lesson_redirects_to_next(self):
        lesson = CourseModule.objects.create(
            course=self.course,
            title='Lesson to delete',
            theory_content='to be gone',
            learning_unit=self.unit,
            order=2
        )
        next_url = reverse('course_detail', args=[self.course.id])
        response = self.client.post(
            reverse('delete_lesson', args=[lesson.id]) + f'?next={next_url}',
            {'next': next_url},
            follow=True
        )
        self.assertRedirects(response, next_url)
        self.assertFalse(CourseModule.objects.filter(id=lesson.id).exists())

    def test_instructor_homepage_logged_in(self):
        self.client.login(username='instructor@example.com', password='StrongPass123!')
        response = self.client.get(reverse('instructor_homepage'))
        self.assertEqual(response.status_code, 200)

    def test_full_unit_step_lesson_flow(self):
        # Create unit
        unit_response = self.client.post(reverse('add_unit') + f'?course_id={self.course.id}', {
            'title': 'Full Flow Unit',
            'course_name': self.course.title
        }, follow=True)
        self.assertEqual(unit_response.status_code, 200)
        unit = LearningUnit.objects.get(title='Full Flow Unit')

        # Add step
        step_response = self.client.post(reverse('add_step', args=[unit.id]) + f'?course_id={self.course.id}', {
            'step_type': 'MCQ',
            'content': 'Test Question',
            'options': '{"A": "1", "B": "2"}',
            'correct_answer': 'B',
            'order': 1
        }, follow=True)
        self.assertEqual(step_response.status_code, 200)
        self.assertTrue(LearningStep.objects.filter(unit=unit).exists())

        # Return to Add Lesson
        lesson_response = self.client.post(reverse('add_lesson_to_course', args=[self.course.id]), {
            'course': self.course.id,
            'title': 'Lesson from Unit Flow',
            'theory_content': 'Auto-linked from unit',
            'learning_unit': unit.id,
            'order': 1
        })
        self.assertEqual(lesson_response.status_code, 302)
        self.assertTrue(CourseModule.objects.filter(title='Lesson from Unit Flow').exists())

    def test_edit_lesson_and_return_to_course(self):
        lesson = CourseModule.objects.create(
            course=self.course,
            title='Initial Lesson',
            theory_content='Before edit',
            learning_unit=self.unit,
            order=1
        )
        next_url = reverse('course_detail', args=[self.course.id])
        response = self.client.post(reverse('edit_lesson', args=[lesson.id]) + f'?next={next_url}', {
            'course': self.course.id,
            'title': 'Edited Lesson',
            'theory_content': 'After edit',
            'learning_unit': self.unit.id,
            'order': 1,
            'next': next_url
        }, follow=True)

        self.assertRedirects(response, next_url)
        lesson.refresh_from_db()
        self.assertEqual(lesson.title, 'Edited Lesson')

    def test_delete_lesson_and_redirect_back(self):
        lesson = CourseModule.objects.create(
            course=self.course,
            title='Lesson To Be Deleted',
            theory_content='Temporary',
            learning_unit=self.unit,
            order=2
        )
        next_url = reverse('course_detail', args=[self.course.id])
        response = self.client.post(reverse('delete_lesson', args=[lesson.id]) + f'?next={next_url}', {
            'next': next_url
        }, follow=True)

        self.assertRedirects(response, next_url)
        self.assertFalse(CourseModule.objects.filter(id=lesson.id).exists())


class LearningUnitViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='instructor1', password='pass123')
        group = Group.objects.create(name='Instructor')
        self.user.groups.add(group)
        self.client = Client()
        self.client.login(username='instructor1', password='pass123')
        self.unit = LearningUnit.objects.create(title='Unit 1', course_name='Math', created_by=self.user)

    def test_view_units_returns_own_units(self):
        response = self.client.get(reverse('view_units'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Unit 1')

    def test_add_unit_creates_new_unit(self):
        response = self.client.post(reverse('add_unit') + '?course_id=1', {
            'title': 'New Unit',
            'course_name': 'Science'
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(LearningUnit.objects.filter(title='New Unit').exists())

class LearningStepTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='instructor2', password='pass123')
        group = Group.objects.create(name='Instructor')
        self.user.groups.add(group)
        self.client = Client()
        self.client.login(username='instructor2', password='pass123')
        self.unit = LearningUnit.objects.create(title='Unit 2', course_name='Science', created_by=self.user)
        self.step = LearningStep.objects.create(
            unit=self.unit,
            step_type='MCQ',
            content='What is 2 + 2?',
            options={"A": "3", "B": "4", "C": "5"},
            correct_answer='B',
            order=1
        )

    def test_view_steps_returns_unit_steps(self):
        response = self.client.get(reverse('view_steps', kwargs={'unit_id': self.unit.id}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'What is 2 + 2?')

    def test_edit_step_updates_step(self):
        response = self.client.post(reverse('edit_step', kwargs={'step_id': self.step.id}), {
            'step_type': 'MCQ',
            'content': 'Updated Question',
            'options': '{"A": "1", "B": "2"}',
            'correct_answer': 'B',
            'order': 1
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.step.refresh_from_db()
        self.assertEqual(self.step.content, 'Updated Question')



class PasswordResetTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user@example.com', email='user@example.com', password='Testpass123!')
        self.reset_url = reverse('reset_password')

    def test_reset_password_page_loads(self):
        response = self.client.get(self.reset_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reset Password")

    def test_reset_password_invalid_email(self):
        response = self.client.post(self.reset_url, {'email': 'invalid@example.com'}, follow=True)
        self.assertContains(response, "This email is not registered.")
        self.assertEqual(len(mail.outbox), 0)

    def test_reset_password_valid_email_sends_email(self):
        response = self.client.post(self.reset_url, {'email': 'user@example.com'}, follow=True)
        self.assertContains(response, "A reset link has been sent to your email.")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("click here", mail.outbox[0].body)

    def test_password_reset_confirm_valid_link(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        url = reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Set New Password")

    def test_password_reset_confirm_post_sets_new_password(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        url = reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
        response = self.client.post(url, {
            'new_password1': 'NewSecurePass123!',
            'new_password2': 'NewSecurePass123!'
        }, follow=True)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewSecurePass123!'))
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User, Group
from django.contrib.messages import get_messages

class AdminInstructorTests(TestCase):
    def setUp(self):
        self.admin_group, _ = Group.objects.get_or_create(name='Admin')
        self.instructor_group, _ = Group.objects.get_or_create(name='Instructor')

        self.admin_user = User.objects.create_user(username='admin', password='adminpass')
        self.admin_user.groups.add(self.admin_group)

        self.client = Client()
        self.client.login(username='admin', password='adminpass')

    def test_admin_adds_instructor_successfully(self):
        response = self.client.post(reverse('admin_add_instructor'), {
            'username': 'new_instructor',
            'email': 'new@instructor.com',  # ← חובה אם הטופס דורש את זה
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }, follow=True)

        # Debug: הדפס שגיאות טופס אם יש
        if response.context and 'form' in response.context:
            print("Form errors:", response.context['form'].errors)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='new_instructor').exists())

        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Instructor added successfully." in str(m) for m in messages))

    def test_admin_deletes_instructor_successfully(self):
        instructor = User.objects.create_user(username='delete_me', password='testpass')
        instructor.groups.add(self.instructor_group)

        url = reverse('delete_instructor', kwargs={'user_id': instructor.id})
        response = self.client.get(url)

        self.assertRedirects(response, reverse('instructor_management'))
        self.assertFalse(User.objects.filter(username='delete_me').exists())


from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import course_name

class CourseAdminTests(TestCase):

    def setUp(self):
        self.client = Client()

        # Create admin user
        self.admin = User.objects.create_user(
            username='adminuser', email='admin@example.com', password='adminpass', is_staff=True
        )
        self.client.login(username='adminuser', password='adminpass')

        # Create a course
        self.course = course_name.objects.create(
            title='Test Course',
            description='Description',
            course_type='Type A',
            estimated_time='2 hours',
            created_by=self.admin
        )

    def test_edit_course_view_post(self):
        """Test editing a course via POST"""
        url = reverse('edit_course', args=[self.course.id])
        response = self.client.post(url, {
            'title': 'Updated Title',
            'description': self.course.description,
            'course_type': self.course.course_type,
            'estimated_time': self.course.estimated_time
        }, follow=True)

        self.assertRedirects(response, reverse('course_detail', args=[self.course.id]))
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, 'Updated Title')

    def test_delete_course_view_post(self):
        """Test deleting a course"""
        url = reverse('delete_course', args=[self.course.id])
        response = self.client.post(url, follow=True)

        self.assertRedirects(response, reverse('courses_overview'))
        self.assertFalse(course_name.objects.filter(id=self.course.id).exists())

class StudentManagementTests(TestCase):

    def setUp(self):
        self.client = Client()

        # Create admin and student users
        self.admin = User.objects.create_user(username='admin', email='admin@test.com', password='admin', is_staff=True)
        self.student1 = User.objects.create_user(username='student1', first_name='Ali', email='ali@test.com', password='123')
        self.student2 = User.objects.create_user(username='student2', first_name='Noor', email='noor@test.com', password='123')

        self.client.login(username='admin', password='admin')

    #def test_student_management_view_list(self):
     #   """Test viewing all students"""
      #  url = reverse('student_management')
      #  response = self.client.get(url)
       # self.assertEqual(response.status_code, 200)
        #self.assertContains(response, 'Ali')
        #self.assertContains(response, 'Noor')

    #def test_student_management_view_search(self):
     #   """Test searching students by name"""
      #  url = reverse('student_management') + '?q=Ali'
       # response = self.client.get(url)
        #self.assertContains(response, 'Ali')
        #self.assertNotContains(response, 'Noor')




class UpdateStudentViewTests(TestCase):
    def setUp(self):
        # Create an admin user and log in
        self.admin_user = User.objects.create_user(username='admin', email='admin@test.com', password='admin123')
        self.admin_user.is_staff = True
        self.admin_user.save()

        # Create a student user to be updated
        self.student = User.objects.create_user(username='student1', email='student1@test.com', password='test123')

        self.client = Client()
        self.client.login(username='admin', password='admin123')

        self.url = reverse('admin_update_student', args=[self.student.id])

    def test_get_update_student_form(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'update_student.html')
        self.assertContains(response, 'Update Student Details')



