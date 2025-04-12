from django.urls import path
from .views import CandidateListCreateView, VoteView

urlpatterns = [
    path('candidates/', CandidateListCreateView.as_view(), name='candidate-list'),
    path('vote/', VoteView.as_view(), name='vote'),
]
