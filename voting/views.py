from django.shortcuts import render
from django.utils.timezone import now
from elections.models import Election, candidate
from rest_framework import generics
from elections.serializers import ElectionSerializer, candidateSerializer
from .models import vote
from .serializers import VoteSerializer
from rest_framework.response import Response


class votingView(generics.ListCreateAPIView):
    serializer_class = ElectionSerializer
    queryset=Election.objects.filter(start_time__gte=now())
    
class candidateView(generics.ListCreateAPIView):
    queryset = candidate.objects.all()
    serializer_class = candidateSerializer
   
class vote(generics.ListCreateAPIView):
    queryset = vote.objects.all()
    serializer_class = VoteSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=201)