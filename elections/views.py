from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from .models import Election, candidate

from .serializers import ElectionSerializer, candidateSerializer

class ElectionListCreateView(generics.ListCreateAPIView):
    queryset = Election.objects.all()
    serializer_class = ElectionSerializer

class candidateListCreateView(generics.ListCreateAPIView):
    queryset = candidate.objects.all()
    serializer_class = candidateSerializer

    def create(self, request, *args, **kwargs):
        election_id = request.data.get('election')
        candidate_name = request.data.get('name')

        if not election_id:
            return Response({"error": "Election ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        if not Election.objects.filter(id=election_id).exists():
            return Response({"error": "Election does not exist."}, status=status.HTTP_400_BAD_REQUEST)

        if candidate.objects.filter(name=candidate_name).exists():
            return Response({"error": "Candidate already exists."}, status=status.HTTP_400_BAD_REQUEST)

        return super().create(request, *args, **kwargs)

class ElectionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Election.objects.all()
    serializer_class = ElectionSerializer
class CandidateDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = candidate.objects.all()
    serializer_class = candidateSerializer

    def perform_update(self, serializer):
        election_id = self.request.data.get('election')
        if election_id:
            election = Election.objects.get(id=election_id)
            serializer.save(election=election)
        else:
            serializer.save()

