from django.utils.html import strip_tags
from rest_framework import serializers
from kampanye.models import Campaign

class CampaignSerializer(serializers.ModelSerializer):
    nama_kandidat = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = '__all__'
        read_only_fields = ['kandidat', 'is_verified']

    def create(self, validated_data):
        validated_data['visi'] = strip_tags(validated_data['visi'])
        validated_data['misi'] = strip_tags(validated_data['misi'])
        validated_data['kandidat'] = self.context['request'].user
        return super().create(validated_data)

    def get_nama_kandidat(self, obj):
        return obj.kandidat.nama_lengkap if obj.kandidat else None
