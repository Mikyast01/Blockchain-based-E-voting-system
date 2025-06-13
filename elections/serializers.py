from .models import Election, candidate
from rest_framework import serializers


class ElectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Election
        fields = '__all__'
        read_only_fields = ('is_active', 'created_at')


class candidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = candidate
        fields = '__all__'
        read_only_fields = ('votes', 'created_at')

    def create(self, validated_data):
        election_id = self.context['request'].data.get('election')
        if election_id:
            election = Election.objects.get(id=election_id)
            validated_data['election'] = election
        return super().create(validated_data)
