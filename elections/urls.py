
from .views import ElectionListCreateView, candidateListCreateView
from django.urls import path
from rest_framework.routers import DefaultRouter


urlpatterns = [
    path('elections/', ElectionListCreateView.as_view(), name='election-list-create'),
    path('candidates/', candidateListCreateView.as_view(), name='candidate-list-create'),
]