from rest_framework import viewsets, permissions
from .models import Campaign
from .serializers import CampaignSerializer
from .permissions import IsKandidat
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action

class CampaignViewSet(viewsets.ModelViewSet):
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer

    def get_permissions(self):
        if self.request.method in ['POST']:
            return [permissions.IsAuthenticated(), IsKandidat()]
        elif self.request.method in ['PATCH', 'PUT']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]  # untuk pemilih melihat kampanye yang sudah diverifikasi

    def get_queryset(self):
        if self.request.user.groups.filter(name="Kandidat").exists():
            return Campaign.objects.filter(kandidat=self.request.user, is_deleted=False)
        return Campaign.objects.filter(is_verified=True, is_deleted=False)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()

        # Mark unverified setiap kali diubah
        instance.is_verified = False
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({
            "message": "Perubahan disimpan. Menunggu verifikasi admin.",
            "data": serializer.data
        })

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.is_verified = False  # optional: perlu verifikasi dulu sebelum hilang beneran
        instance.save()
        return Response({"message": "Kampanye ditandai untuk dihapus. Menunggu persetujuan admin."}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def verify(self, request, pk=None):
        campaign = self.get_object()
        campaign.is_verified = True
        campaign.save()
        return Response({"message": "Kampanye berhasil diverifikasi dan dipublikasikan."})
    
    def get_object(self):
        obj = super().get_object()
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            if obj.kandidat != self.request.user and not self.request.user.is_staff:
                raise PermissionDenied("Kamu tidak bisa mengubah kampanye orang lain.")
        return obj

