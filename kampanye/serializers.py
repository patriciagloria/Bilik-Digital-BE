from django.utils.html import strip_tags
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from rest_framework import serializers
from kampanye.models import Campaign
from kampanye.utils.sanitize import sanitize_and_warn

class CampaignSerializer(serializers.ModelSerializer):
    nama_kandidat = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = '__all__'
        read_only_fields = ['kandidat', 'is_verified']

    def create(self, validated_data):
        request_user = self.context['request'].user

        # Hanya bersihkan input, tidak memblok
        validated_data['visi'] = sanitize_and_warn('visi', validated_data.get('visi', ''))
        validated_data['misi'] = sanitize_and_warn('misi', validated_data.get('misi', ''))

        # Validasi URL masih perlu (karena berpotensi eksploitasi open redirect)
        url = validated_data.get('materi', '').strip()
        validator = URLValidator(schemes=["https"])
        try:
            validator(url)
        except ValidationError:
            raise serializers.ValidationError({'materi': 'URL materi harus valid dan diawali dengan https://'})

        validated_data['materi'] = url
        validated_data['kandidat'] = request_user

        return super().create(validated_data)

    def get_nama_kandidat(self, obj):
        return obj.kandidat.nama_lengkap if obj.kandidat else None
