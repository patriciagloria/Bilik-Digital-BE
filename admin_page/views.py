from rest_framework import viewsets, permissions
from .models import User, EventPemilu, Kandidat, Kampanye, DatumVoting, Voters, Admin
from .serializers import (
    UserSerializer, EventPemiluSerializer, KandidatSerializer, KampanyeSerializer,
    DatumVotingSerializer, VotersSerializer, AdminSerializer
)

# View untuk User
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

# View untuk EventPemilu
class EventPemiluViewSet(viewsets.ModelViewSet):
    queryset = EventPemilu.objects.all()
    serializer_class = EventPemiluSerializer
    permission_classes = [permissions.IsAuthenticated]

# View untuk Kandidat
class KandidatViewSet(viewsets.ModelViewSet):
    queryset = Kandidat.objects.all()
    serializer_class = KandidatSerializer
    permission_classes = [permissions.IsAuthenticated]

# View untuk Kampanye
class KampanyeViewSet(viewsets.ModelViewSet):
    queryset = Kampanye.objects.all()
    serializer_class = KampanyeSerializer
    permission_classes = [permissions.IsAuthenticated]

# View untuk DatumVoting
class DatumVotingViewSet(viewsets.ModelViewSet):
    queryset = DatumVoting.objects.all()
    serializer_class = DatumVotingSerializer
    permission_classes = [permissions.IsAuthenticated]

# View untuk Voters
class VotersViewSet(viewsets.ModelViewSet):
    queryset = Voters.objects.all()
    serializer_class = VotersSerializer
    permission_classes = [permissions.IsAuthenticated]

# View untuk Admin
class AdminViewSet(viewsets.ModelViewSet):
    queryset = Admin.objects.all()
    serializer_class = AdminSerializer
    permission_classes = [permissions.IsAdminUser]
