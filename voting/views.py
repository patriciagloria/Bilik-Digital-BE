from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Vote, Candidate
from .serializers import VoteSerializer, CandidateSerializer
from authentication.permissions import IsWarga

class CandidateListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsWarga]
    queryset = Candidate.objects.all()
    serializer_class = CandidateSerializer

class VoteView(APIView):
    permission_classes = [IsAuthenticated, IsWarga]

    def post(self, request):
        if Vote.objects.filter(user=request.user).exists():
            return Response({"message": "Anda sudah memberikan suara!"},
                            status=status.HTTP_400_BAD_REQUEST)
        serializer = VoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response({"message": "Voting berhasil!"},
                            status=status.HTTP_201_CREATED)
        return Response(serializer.errors,
                        status=status.HTTP_400_BAD_REQUEST)
