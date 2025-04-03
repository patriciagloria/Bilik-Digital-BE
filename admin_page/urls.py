from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, EventPemiluViewSet, KandidatViewSet, KampanyeViewSet, 
    DatumVotingViewSet, VotersViewSet, AdminViewSet
)

# Gunakan DefaultRouter untuk secara otomatis menangani URL endpoints
router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'elections', EventPemiluViewSet, basename='election')
router.register(r'candidates', KandidatViewSet, basename='candidate')
router.register(r'campaigns', KampanyeViewSet, basename='campaign')
router.register(r'votings', DatumVotingViewSet, basename='datumvoting')
router.register(r'voters', VotersViewSet, basename='voters')
router.register(r'admins', AdminViewSet, basename='admin')

urlpatterns = [
    path('api/', include(router.urls)),  # Menghubungkan router ke API
]
