from rest_framework import status, viewsets
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import ResumeAnalysis
from .serializers import ResumeAnalysisSerializer
from .utils import extract_text_from_pdf, clean_text, ask_ollama_structured


RESUME_SCHEMA = {
    "type": "object",
    "properties": {
        "strengths": {
            "type": "array",
            "items": {"type": "string"}
        },
        "weak_points": {
            "type": "array",
            "items": {"type": "string"}
        },
        "ats_suggestions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "better_wording": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "original": {"type": "string"},
                    "improved": {"type": "string"}
                },
                "required": ["original", "improved"]
            }
        },
        "score": {"type": "integer"},
        "summary": {"type": "string"}
    },
    "required": [
        "strengths",
        "weak_points",
        "ats_suggestions",
        "better_wording",
        "score",
        "summary"
    ]
}


class ResumeAnalysisViewSet(viewsets.ModelViewSet):
    queryset = ResumeAnalysis.objects.all().order_by("-created_at")
    serializer_class = ResumeAnalysisSerializer
    parser_classes = [MultiPartParser, FormParser]

    def create(self, request, *args, **kwargs):
        if "resume" not in request.FILES:
            return Response(
                {"resume": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST
            )

        instance = ResumeAnalysis.objects.create(resume=request.FILES["resume"])

        extracted_text = extract_text_from_pdf(instance.resume.path)
        cleaned_text = clean_text(extracted_text)

        prompt = f"""
You are an expert ATS resume reviewer.

Return ONLY valid JSON matching this schema:
{RESUME_SCHEMA}

Rules:
- Do not add markdown.
- Do not add explanations outside JSON.
- Be concise.
- Score must be from 0 to 100.
- Better wording must be useful and realistic.

Resume text:
{cleaned_text}
"""

        analysis = ask_ollama_structured(prompt, RESUME_SCHEMA)

        instance.extracted_text = extracted_text
        instance.analysis = analysis
        instance.save(update_fields=["extracted_text", "analysis"])

        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_201_CREATED)



# from rest_framework import viewsets
# from rest_framework.response import Response
# from rest_framework import status

# from .models import ResumeAnalysis
# from .serializers import ResumeAnalysisSerializer
# from .utils import extract_text_from_pdf, ask_ollama


# class ResumeAnalysisViewSet(viewsets.ModelViewSet):

#     queryset = ResumeAnalysis.objects.all().order_by('-created_at')
#     serializer_class = ResumeAnalysisSerializer

#     def create(self, request, *args, **kwargs):

#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)

#         instance = serializer.save()

#         resume_path = instance.resume.path

#         # Extract text
#         extracted_text = extract_text_from_pdf(resume_path)

#         # AI Prompt
#         prompt = f"""
#         You are a professional ATS resume reviewer.

#         Analyze the following resume.

#         Return:

#         1. Strengths
#         2. Weaknesses
#         3. ATS Improvements
#         4. Better Wording
#         5. Resume Score out of 100
#         6. Final Summary

#         Resume:
#         {extracted_text}
#         """

#         # Ollama Response
#         analysis_result = ask_ollama(prompt)

#         # Save results
#         instance.extracted_text = extracted_text
#         instance.analysis = analysis_result
#         instance.save()

#         output_serializer = self.get_serializer(instance)

#         return Response(
#             output_serializer.data,
#             status=status.HTTP_201_CREATED
#         )
    
