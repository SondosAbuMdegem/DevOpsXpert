from django.urls import path

from . import views
from .views import InstructorLoginView, instructor_homepage, instructor_logout_view, quiz_list_view
from django.contrib.auth.views import LogoutView
from .views import course_list
from .views import admin_login_view, admin_homepage, admin_logout_view
from django.urls import path
from . import views
from django.contrib import admin
from django.urls import path, include
from .views import view_steps
from .views import student_progress_view



from django.conf import settings
from django.conf.urls.static import static
from .views import student_management_view, delete_student
from .views import instructor_management_view,admin_add_instructor_view, delete_instructor
from django.contrib.auth import views as auth_views

from .views import reset_password_view, reset_confirm_view
from django.urls import path
from django.urls import path
from .views import LearningUnitStepsView, SubmitAnswerView, student_quiz_view
from .views import student_quiz_view
from django.urls import path
from django.urls import path
from .views import (
    LearningUnitStepsView,
    SubmitAnswerView,
    get_student_progress,
    student_quiz_view,
    quiz_list_view,
    student_progress_view
)

urlpatterns = [
    path('', views.main_homepage, name='main_homepage'),
    path('student/signup/', views.student_signup_view, name='student_signup'),
    path('student/login/', views.user_login_view, name='student_login'),
    path('student/home/', views.student_homepage, name='student_homepage'),
    path('student/logout/', views.student_logout_view, name='student_logout'),
    path('instructor/login/', views.instructor_login_view, name='instructor_login'),
    path('instructor/homepage/', views.instructor_homepage, name='instructor_homepage'),

    path('instructor/logout/', instructor_logout_view, name='instructor_logout'),

    path('admin-panel/login/', admin_login_view, name='admin_login'),
    path('admin-panel/home/', admin_homepage, name='admin_homepage'),
    path('admin-panel/logout/', admin_logout_view, name='admin_logout'),
    path('api/learning-units/', views.get_learning_units, name='get_learning_units'),
    path('api/learning-units/<int:unit_id>/', views.get_learning_unit, name='get_learning_unit'),

    path('api/manage-units/', views.manage_learning_unit, name='create_learning_unit'),
    path('api/manage-units/<int:unit_id>/', views.manage_learning_unit, name='edit_delete_learning_unit'),

    path('instructor/units/', views.view_units, name='view_units'),
    path('instructor/units/add/', views.add_unit, name='add_unit'),
    path('instructor/steps/edit/<int:step_id>/', views.edit_step, name='edit_step'),
    path('instructor/units/edit/<int:unit_id>/', views.edit_unit, name='edit_unit'),


    path('instructor/units/delete/<int:unit_id>/', views.delete_unit, name='delete_unit'),
    path('instructor/units/<int:unit_id>/add-step/', views.add_step, name='add_step'),
    path('instructor/units/', views.instructor_units_view, name='view_units'),

path('instructor/units/<int:unit_id>/steps/', views.view_steps, name='view_steps'),

path('instructor/units/<int:unit_id>/steps/', view_steps, name='view_steps'),

path('instructor/units/', views.view_units, name='view_units'),
path('units/<int:unit_id>/steps/', views.view_steps, name='view_steps'),


    path('courses/', views.courses_overview, name='courses_overview'),
    path('courses/<int:course_id>/', views.course_detail, name='course_detail'),
path('student/course/<int:course_id>/', views.course_detail_student, name='course_detail_student'),
    path('courses/', course_list, name='course_list'),
    path('instructor/create-course/', views.create_course, name='create_course'),
    path('instructor/add-lesson/', views.add_lesson, name='add_lesson'),
    path('instructor/edit-lesson/<int:lesson_id>/', views.edit_lesson, name='edit_lesson'),
    path('instructor/delete-lesson/<int:lesson_id>/', views.delete_lesson, name='delete_lesson'),
    path('instructor/course/<int:course_id>/lessons/', views.course_lessons, name='course_lessons'),
    path('instructor/module/<int:module_id>/quiz/add/', views.add_quiz_question, name='add_quiz_question'),
    path('instructor/module/<int:module_id>/quiz/', views.view_quiz_questions, name='view_quiz_questions'),
    path('instructor/quiz/<int:question_id>/delete/', views.delete_quiz_question, name='delete_quiz_question'),
    path('lesson/<int:lesson_id>/instructor/', views.lesson_detail, name='lesson_detail'),
    path('lesson/<int:lesson_id>/student/', views.lesson_detail_student, name='lesson_detail_student'),
    path('interactive/add-step/<int:unit_id>/', views.add_step, name='add_step'),
    path('instructor/add-lesson/<int:course_id>/', views.add_lesson, name='add_lesson_to_course'),
    path('search/', views.search_courses, name='search_courses'),
    path('instructor/edit-course/<int:course_id>/', views.edit_course, name='edit_course'),
    path('instructor/delete-course/<int:course_id>/', views.delete_course, name='delete_course'),


    path('admin-panel/students/', student_management_view, name='student_management'),
    path('admin-panel/students/delete/<int:user_id>/', delete_student, name='delete_student'),
    path('admin-panel/students/add/', views.admin_add_student_view, name='admin_add_student'),

    path('admin-panel/instructors/', instructor_management_view, name='instructor_management'),
path('admin-panel/instructors/add/', admin_add_instructor_view, name='admin_add_instructor'),
    path('admin-panel/instructors/delete/<int:user_id>/', delete_instructor, name='delete_instructor'),

    path('student/feedback/', views.submit_feedback, name='submit_feedback'),
    path('feedback/thanks/', views.feedback_thank_you, name='feedback_thank_you'),

   path('instructor/feedbacks/', views.all_feedbacks, name='all_feedbacks'),
   path('instructor/feedbacks/<int:feedback_id>/', views.feedback_detail, name='feedback_detail'),
    path('admin-panel/feedbacks/<int:feedback_id>/', views.Admin_feedback_details, name='Admin_feedback_details'),

    path('admin-panel/feedbacks/', views.admin_feedbacks, name='admin_feedbacks'),
    path('admin-panel/feedbacks/delete/<int:feedback_id>/', views.delete_feedback, name='delete_feedback'),
    path('feedbacks/', views.view_feedbacks, name='view_feedbacks'),
path('reset_password/', reset_password_view, name='reset_password'),
path('reset_password_sent/', auth_views.PasswordResetDoneView.as_view(template_name='registration/reset_password.html'), name='password_reset_done'),

    # الرابط الذي يُرسل للمستخدم
    path('reset/<uidb64>/<token>/', reset_confirm_view, name='password_reset_confirm'),
    path('student/courses/', views.course_list, name='student_courses'),  # ✅ match the template
    path('student/courses-gallery/', views.student_course_gallery, name='student_course_gallery'),
    path('api/learning-unit/<int:unit_id>/steps/', LearningUnitStepsView.as_view()),
    path('student/quiz/<int:unit_id>/', student_quiz_view, name='student-quiz'),
    path('student/quizzes/', quiz_list_view, name='quiz-list'),
    path('api/submit-answer/', SubmitAnswerView.as_view(), name='submit-answer'),
    path('student/progress/<int:unit_id>/', views.student_progress_view, name='student-progress-page'),
    path('api/student-progress/<int:unit_id>/', views.get_student_progress, name='student-progress-api'),
    path('student/progress/<int:unit_id>/', student_progress_view, name='student_progress'),

    path('admin/search-students/', views.search_students, name='search_students'),


    path('admin-panel/students/<int:student_id>/update/', views.update_student, name='admin_update_student'),
path('admin-panel/students/', views.student_management_view, name='admin_user_list'),

    path('student/course/<int:course_id>/', views.course_detail_student, name='course_detail_student'),
path('student/progress/', views.student_all_progress_view, name='student-all-progress'),


]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)