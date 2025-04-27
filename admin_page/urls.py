from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'elections', views.ElectionViewSet)
router.register(r'candidates', views.CandidateViewSet)
router.register(r'campaigns', views.CampaignViewSet)
router.register(r'voters', views.VoterViewSet, basename='voter')

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard-stats/', views.dashboard_stats, name='dashboard-stats'),
    path('election-info/', views.ElectionInfoView.as_view(), name='election-info'),
]
