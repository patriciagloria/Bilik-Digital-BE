from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Vote  # Ganti Candidate dengan Campaign
from .serializers import VoteSerializer
from authentication.permissions import IsVoter
from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from kampanye.models import Campaign  # Ganti Candidate dengan Campaign
from kampanye.serializers import CampaignSerializer  # Ganti CandidateSerializer dengan CampaignSerializer

class VoteView(APIView):
    permission_classes = [IsAuthenticated, IsVoter]

    def post(self, request):
        # Pastikan 'campaign' ada dalam request data
        candidate_id = request.data.get('candidate_id')  # Ganti 'candidate' menjadi 'campaign'
        if not candidate_id:
            return Response({"error": "Candidate ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Cek jika user sudah memberikan suara untuk kampanye yang sama
        if Vote.objects.filter(user=request.user, candidate_id=candidate_id).exists():
            return Response({"message": "Anda sudah memberikan suara untuk kampanye ini!"}, 
                             status=status.HTTP_400_BAD_REQUEST)

        # Serialize dan simpan data vote
        serializer = VoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user, candidate_id=candidate_id)  # Simpan vote dengan campaign
            return Response({"message": "Voting berhasil!"}, status=status.HTTP_201_CREATED)

        # Jika serializer tidak valid, kembalikan error
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def get(self, request):
        return Response(
            {"message": "Gunakan metode POST untuk melakukan voting."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )


class CampaignListCreateView(generics.ListCreateAPIView):
    queryset = Campaign.objects.all()  # Ambil data dari tabel Campaign
    serializer_class = CampaignSerializer  # Gunakan serializer untuk Campaign
