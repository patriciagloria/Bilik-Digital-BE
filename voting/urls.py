from django.urls import path
from .views import CandidateListView, VoteView, CandidateVotesView

urlpatterns = [
    path('candidates/', CandidateListView.as_view(), name='candidate-list'),
    path('vote/', VoteView.as_view(), name='vote'),
    path('candidate-votes/<int:candidate_id>/', CandidateVotesView.as_view(), name='candidate-votes'),
]