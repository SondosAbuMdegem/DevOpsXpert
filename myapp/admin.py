from django.contrib import admin
from .models import course_name
from .models import LearningUnit, LearningStep, StudentAnswer



@admin.register(LearningUnit)
class LearningUnitAdmin(admin.ModelAdmin):
    list_display = ('title', 'course_name', 'created_by')
    search_fields = ('title', 'course_name')
    list_filter = ('course_name',)
    ordering = ('course_name', 'title')

admin.site.register(course_name)
# Register your models here.
from django.contrib import admin
from .models import Feedback

admin.site.register(Feedback)
@admin.register(LearningStep)
class LearningStepAdmin(admin.ModelAdmin):
    list_display = ('step_type', 'content', 'unit', 'order')
    search_fields = ('content',)
    list_filter = ('step_type',)
    ordering = ('unit', 'order')

@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    list_display = ('student', 'step', 'answer', 'is_correct', 'timestamp')
    search_fields = ('student__username', 'answer')
    list_filter = ('is_correct', 'timestamp')
    ordering = ('-timestamp',)


