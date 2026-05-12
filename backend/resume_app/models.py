from django.db import models


class ResumeAnalysis(models.Model):
    resume = models.FileField(upload_to="resumes/")
    extracted_text = models.TextField(blank=True)
    analysis = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ResumeAnalysis #{self.id}"
    