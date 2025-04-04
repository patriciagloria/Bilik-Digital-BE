# from rest_framework import viewsets
# from rest_framework.response import Response
# from rest_framework.permissions import IsAdminUser
# from .models import CampaignReview, AdminPage
# from .serializers import CampaignReviewSerializer, AdminPageSerializer

# class CampaignReviewViewSet(viewsets.ModelViewSet):
#     queryset = CampaignReview.objects.all()
#     serializer_class = CampaignReviewSerializer
#     permission_classes = [IsAdminUser]  # Hanya admin yang bisa akses

#     def perform_create(self, serializer):
#         """Otomatis set reviewer berdasarkan admin yang sedang login."""
#         admin = AdminPage.objects.get(user=self.request.user)
#         serializer.save(reviewed_by=admin)

# class AdminPageViewSet(viewsets.ModelViewSet):
#     queryset = AdminPage.objects.all()
#     serializer_class = AdminPageSerializer
#     permission_classes = [IsAdminUser]



# elections/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from authentication.permissions import IsAdmin
from .models import Election, Candidate, Campaign, Voter, Vote
from authentication.models import CustomUser, Role
from .serializers import ElectionSerializer, CandidateSerializer, CampaignSerializer, VoterSerializer
from django.utils import timezone
from django.db.models import Count
from rest_framework.decorators import api_view, permission_classes


class ElectionViewSet(viewsets.ModelViewSet):
    queryset = Election.objects.all()
    serializer_class = ElectionSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    @action(detail=True, methods=['get'])
    def voting_distribution(self, request, pk=None):
        """Get voting distribution data for a specific election"""
        election = self.get_object()
        
        # Get vote counts per candidate
        votes = Vote.objects.filter(election=election).values(
            'candidate__user__nama_lengkap',
            'candidate__party'
        ).annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Format data for frontend chart
        data = {
            'labels': [f"{vote['candidate__user__nama_lengkap']} ({vote['candidate__party']})" for vote in votes],
            'data': [vote['count'] for vote in votes],
            'election_name': election.name,
            'total_votes': sum(vote['count'] for vote in votes)
        }
        
        return Response(data)


class CandidateViewSet(viewsets.ModelViewSet):
    queryset = Candidate.objects.all()
    serializer_class = CandidateSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        candidate = self.get_object()
        candidate.status = 'Verified'
        candidate.save()
        return Response({'status': 'candidate approved'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        candidate = self.get_object()
        candidate.status = 'Rejected'
        candidate.save()
        return Response({'status': 'candidate rejected'})


class CampaignViewSet(viewsets.ModelViewSet):
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        campaign = self.get_object()
        campaign.status = 'Approved'
        campaign.save()
        return Response({'status': 'campaign approved'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        campaign = self.get_object()
        campaign.status = 'Rejected'
        campaign.save()
        return Response({'status': 'campaign rejected'})


class VoterViewSet(viewsets.ModelViewSet):
    serializer_class = VoterSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get_queryset(self):
        return Voter.objects.all().select_related('user')
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        voter = self.get_object()
        voter.status = 'Verified'
        voter.verification_date = timezone.now()
        voter.save()
        
        # Also update is_approved in CustomUser for backward compatibility
        voter.user.is_approved = True
        voter.user.save()
        
        return Response({'status': 'voter approved'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        voter = self.get_object()
        voter.status = 'Rejected'
        voter.save()
        
        # Also update is_approved in CustomUser for backward compatibility
        voter.user.is_approved = False
        voter.user.save()
        
        return Response({'status': 'voter rejected'})
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending voters"""
        pending_voters = Voter.objects.filter(status='Pending')
        serializer = self.get_serializer(pending_voters, many=True)
        return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def dashboard_stats(request):
    """API endpoint for getting dashboard statistics"""
    elections_count = Election.objects.count()
    voters_count = Voter.objects.count()
    candidates_count = Candidate.objects.count()
    campaigns_count = Campaign.objects.count()
    
    # Get counts by status
    pending_voters = Voter.objects.filter(status='Pending').count()
    verified_voters = Voter.objects.filter(status='Verified').count()
    
    pending_candidates = Candidate.objects.filter(status='Pending').count()
    verified_candidates = Candidate.objects.filter(status='Verified').count()
    
    pending_campaigns = Campaign.objects.filter(status='Pending').count()
    approved_campaigns = Campaign.objects.filter(status='Approved').count()
    
    data = {
        'elections': {
            'total': elections_count,
            'upcoming': Election.objects.filter(status='Upcoming').count(),
            'ongoing': Election.objects.filter(status='Ongoing').count(),
            'completed': Election.objects.filter(status='Completed').count(),
        },
        'voters': {
            'total': voters_count,
            'pending': pending_voters,
            'verified': verified_voters,
            'rejected': voters_count - pending_voters - verified_voters,
        },
        'candidates': {
            'total': candidates_count,
            'pending': pending_candidates,
            'verified': verified_candidates,
            'rejected': candidates_count - pending_candidates - verified_candidates,
        },
        'campaigns': {
            'total': campaigns_count,
            'pending': pending_campaigns,
            'approved': approved_campaigns,
            'rejected': campaigns_count - pending_campaigns - approved_campaigns,
        }
    }
    
    return Response(data)