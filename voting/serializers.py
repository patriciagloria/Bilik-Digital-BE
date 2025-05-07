from rest_framework import serializers
from .models import Vote

class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ['user_id', 'candidate_id', 'timestamp']
        read_only_fields = ['timestamp']  # Timestamp dibuat otomatis saat vote disimpan

