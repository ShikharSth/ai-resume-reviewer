from rest_framework.routers import DefaultRouter
from .views import ResumeAnalysisViewSet

router = DefaultRouter()

router.register(
    r'resume-analysis',
    ResumeAnalysisViewSet,
    basename='resume-analysis'
)

urlpatterns = router.urls
