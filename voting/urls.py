from .views import votingView, candidateView
from django.urls import path

urlpatterns = [
    path('elections/', votingView.as_view(), name='election-list-create'),
    path('candidates/', candidateView.as_view(), name='candidate-list-create'),
]