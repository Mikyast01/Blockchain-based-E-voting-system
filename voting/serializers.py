from .models import vote
from elections.models import Election, candidate
from rest_framework import serializers

class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = vote
        fields = ['id', 'election', 'user', 'voted_at', 'confirmation_sent']
        read_only_fields = ['id', 'voted_at']
    
    def create(self, validated_data):
        # Custom logic can be added here if needed
        return super().create(validated_data)
    
class ElectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Election
        fields = ['id', 'name', 'description', 'start_date', 'end_date']
        read_only_fields = ['id']
   
class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = candidate
        fields = ['id', 'name', 'election', 'party', 'votes']
        read_only_fields = ['id', 'votes']
    