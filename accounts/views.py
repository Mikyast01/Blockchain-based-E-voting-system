from django.shortcuts import render
from elections.models import Election, candidate
from elections.serializers import ElectionSerializer,candidateSerializer
# Create your views here.
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status,request
from .models import User
from .serializers import UserSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import MyTokenObtainPairSerializer
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth import get_user_model

User = get_user_model()



permission = Permission.objects.get(codename='add_user')


class RegisterUserView(generics.CreateAPIView):
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
class MyLoginView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer

class agent(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    
    def post(self, request, *args, **kwargs):
        user = request.user
        if user.user_type != 'AGENT':
            return Response({"error": "You do not have permission to create users."}, status=status.HTTP_403_FORBIDDEN)

        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class Observer(generics.ListAPIView):
     def get(self, request, *args, **kwargs):
        elections = Election.objects.filter(election_type='NATIONAL')
        candidates = candidate.objects.filter(election__election_type='NATIONAL')

        election_data = ElectionSerializer(elections, many=True).data
        candidate_data = candidateSerializer(candidates, many=True).data

        return Response({
            'elections': election_data,
            'candidates': candidate_data
        })
     