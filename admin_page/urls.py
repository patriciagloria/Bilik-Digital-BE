from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CampaignReviewViewSet, AdminPageViewSet

router = DefaultRouter()
router.register(r'admin-pages', AdminPageViewSet)
router.register(r'campaign-reviews', CampaignReviewViewSet)

urlpatterns = router.urls