from rest_framework import serializers
from .models import ResumeAnalysis


class ResumeAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeAnalysis
        fields = "__all__"
        read_only_fields = ("extracted_text", "analysis", "created_at")
        


# from rest_framework import serializers
# from .models import ResumeAnalysis


# class ResumeAnalysisSerializer(serializers.ModelSerializer):

#     class Meta:
#         model = ResumeAnalysis
#         fields = '__all__'
#         read_only_fields = (
#             'analysis',
#             'extracted_text',
#             'created_at',
#         )