from rest_framework import serializers
from authentication.models import CustomUser
from kampanye.models import Campaign
from .models import AdminPage, CampaignReview

class AdminPageSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()  # Menampilkan nama lengkap admin

    class Meta:
        model = AdminPage
        fields = ['id', 'user']

class CampaignReviewSerializer(serializers.ModelSerializer):
    campaign = serializers.StringRelatedField()  # Menampilkan ID/nama kampanye
    reviewed_by = AdminPageSerializer(read_only=True)  # Menampilkan info admin yang mereview

    class Meta:
        model = CampaignReview
        fields = ['id', 'campaign', 'reviewed_by', 'review_notes', 'is_approved', 'reviewed_at']
