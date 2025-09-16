from rest_framework import serializers
from .models import LearningUnit, LearningStep, StudentAnswer

class LearningStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningStep
        fields = ['id', 'step_type', 'content', 'options', 'hint', 'order']

class LearningUnitSerializer(serializers.ModelSerializer):
    steps = LearningStepSerializer(many=True, read_only=True)

    class Meta:
        model = LearningUnit
        fields = ['id', 'title', 'created_by', 'steps']

class StudentAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentAnswer
        fields = ['id', 'student', 'step', 'answer', 'is_correct', 'timestamp']
