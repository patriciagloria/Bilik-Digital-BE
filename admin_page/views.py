from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from .models import CampaignReview, AdminPage
from .serializers import CampaignReviewSerializer, AdminPageSerializer

class CampaignReviewViewSet(viewsets.ModelViewSet):
    queryset = CampaignReview.objects.all()
    serializer_class = CampaignReviewSerializer
    permission_classes = [IsAdminUser]  # Hanya admin yang bisa akses

    def perform_create(self, serializer):
        """Otomatis set reviewer berdasarkan admin yang sedang login."""
        admin = AdminPage.objects.get(user=self.request.user)
        serializer.save(reviewed_by=admin)

class AdminPageViewSet(viewsets.ModelViewSet):
    queryset = AdminPage.objects.all()
    serializer_class = AdminPageSerializer
    permission_classes = [IsAdminUser]
