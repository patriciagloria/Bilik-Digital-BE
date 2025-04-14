from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Vote, Candidate
from .serializers import VoteSerializer
from authentication.permissions import IsVoter
from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from .models import Candidate
from .serializers import CandidateSerializer

class VoteView(APIView):
    permission_classes = [IsAuthenticated, IsVoter]

    def post(self, request):
        # Ensure 'candidate_id' is present in the request data
        candidate_id = request.data.get('candidate')
        if not candidate_id:
            return Response({"error": "Candidate ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            print("DEBUG: Candidate ID is missing in the request data.")

        # Check if the user has already voted for this candidate
        if Vote.objects.filter(user=request.user, candidate_id=candidate_id).exists():
            return Response({"message": "Anda sudah memberikan suara untuk kandidat ini!"}, 
                            status=status.HTTP_400_BAD_REQUEST)
            print("DEBUG: User has already voted for this candidate.")

        # Serialize the vote data and save it
        serializer = VoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user, candidate_id=candidate_id)  # Ensuring candidate is linked
            return Response({"message": "Voting berhasil!"}, status=status.HTTP_201_CREATED)
            print("DEBUG: Vote saved successfully.")
        
        # Return errors if the serializer is invalid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        print("DEBUG: Serializer is invalid.", serializer.errors)

    def get(self, request):
        return Response({"message": "Gunakan metode POST untuk melakukan voting."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    
    
class CandidateListCreateView(generics.ListCreateAPIView):
    queryset = Candidate.objects.all()
    serializer_class = CandidateSerializer
