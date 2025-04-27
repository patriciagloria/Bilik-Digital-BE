from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Vote
from .serializers import VoteSerializer
from authentication.permissions import IsAdmin, IsVoter
from rest_framework.permissions import IsAuthenticated, AllowAny
from authentication.models import CustomUser

class VoteView(APIView):
    permission_classes = [IsAuthenticated, IsVoter]

    def post(self, request):
        print(request.data)  # Debugging line to check request data

        # Pastikan voter sudah disetujui oleh admin
        if not request.user.is_approved:
            return Response(
                {"message": "Anda belum disetujui oleh admin untuk memberikan suara."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Pastikan 'candidate_id' ada di request data
        candidate_id = request.data.get('candidate')
        print(candidate_id)
        if not candidate_id:
            return Response(
                {"error": "Candidate ID is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Pastikan kandidat ada di database
        try:
            candidate = CustomUser.objects.get(user_id=candidate_id, role_id=2)
            print(candidate)
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "Candidate not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Cek apakah user sudah memberikan suara
        if Vote.objects.filter(user=request.user).exists():
            return Response(
                {"message": "Anda sudah memberikan suara!"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Simpan data vote
        serializer = VoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user, candidate=candidate)
            return Response(
                {"message": "Voting berhasil!"},
                status=status.HTTP_201_CREATED,
            )

        # Jika serializer tidak valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def get(self, request):
        return Response(
            {"message": "Gunakan metode POST untuk melakukan voting."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

class CandidateListView(APIView):
    permission_classes = [AllowAny]  


    def get(self, request):
        # Ambil semua kandidat dengan role_id = 2
        candidates = CustomUser.objects.filter(role_id=2, is_active=True)

        data = [
            {
                "id": str(candidate.user_id),
                "name": candidate.nama_lengkap,
                "email": candidate.email,
                "address": candidate.address,
                "provinsi": candidate.provinsi,
                "kota_asal": candidate.kota_asal,
            }
            for candidate in candidates
        ]
        return Response(data)

class CandidateVotesView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request, candidate_id):
        try:
            # Ambil kandidat tertentu
            candidate = CustomUser.objects.get(user_id=candidate_id, role_id=2)

            # Gunakan related_name 'votes' untuk mendapatkan semua suara kandidat
            votes = candidate.votes.all()

            data = [
                {
                    "user_id": vote.user.id,
                    "user_name": vote.user.username,
                    "timestamp": vote.timestamp,
                }
                for vote in votes
            ]

            return Response(data)
        except CustomUser.DoesNotExist:
            return Response({"error": "Candidate not found"}, status=status.HTTP_404_NOT_FOUND)
