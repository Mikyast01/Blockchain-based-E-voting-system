from django.shortcuts import render
from django.utils.timezone import now, make_aware, is_naive
from datetime import datetime
from django.utils.dateparse import parse_datetime

from rest_framework.permissions import IsAuthenticated
# Create your views here.
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from .models import Election, candidate
from organization.models import OrganizationMember
from .serializers import ElectionSerializer, candidateSerializer




class ElectionListCreateView(generics.ListCreateAPIView):
    queryset = Election.objects.all()
    serializer_class = ElectionSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        user = request.user
        data = request.data

        election_title = data.get('title')
        election_type = data.get('election_type')
        start_time = data.get('start_time')
        organization_id = data.get('organization_id')

        if not election_title:
            return Response({"error": "Election title is required."}, status=status.HTTP_400_BAD_REQUEST)

        if Election.objects.filter(title=election_title).exists():
            return Response({"error": "Election already exists."}, status=status.HTTP_400_BAD_REQUEST)

        if not start_time:
            return Response({"error": "start_time is required."}, status=status.HTTP_400_BAD_REQUEST)

        start_datetime = parse_datetime(start_time)
        if not start_datetime:
            return Response({"error": "Invalid datetime format. Use ISO 8601 format like YYYY-MM-DDTHH:MM:SS"},
                            status=status.HTTP_400_BAD_REQUEST)

        if is_naive(start_datetime):
            start_datetime = make_aware(start_datetime)

        if now() > start_datetime:
            return Response({"error": "Election start time cannot be in the past."},
                            status=status.HTTP_400_BAD_REQUEST)
        print("start_datetime:", start_datetime)
        print("now():", now())


        if election_type == 'ORGANIZATION':
            is_manager = OrganizationMember.objects.filter(
                user=user,
                organization_id=organization_id,
                role='MANAGER',
                is_active=True
            ).exists()

            if not is_manager:
                return Response({"error": "Only managers can create organizational elections."},
                                status=status.HTTP_403_FORBIDDEN)

        # If all validations pass, let serializer create the Election
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)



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
        

