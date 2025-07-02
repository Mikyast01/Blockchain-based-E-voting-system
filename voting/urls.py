from .views import DeployElectionContractAPIView, VotingView, CandidateView,VoteView, CastVoteAPIView
from django.urls import path

urlpatterns = [
    path('elections/', VotingView.as_view(), name='election-list-create'),
    path('candidates/', CandidateView.as_view(), name='candidate-list-create'),
    path('votes/', VoteView.as_view(), name='vote-list-create'),
    path('elections/<int:election_id>/vote/', CastVoteAPIView.as_view(), name='cast_vote'),
    path('elections/<int:election_id>/deploy/', DeployElectionContractAPIView.as_view(), name='deploy_contract'),

]