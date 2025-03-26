from rest_framework import serializers
from .models import Campaign

class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = '__all__'
        read_only_fields = ['kandidat', 'is_verified']

    def create(self, validated_data):
        validated_data['kandidat'] = self.context['request'].user
        return super().create(validated_data)
