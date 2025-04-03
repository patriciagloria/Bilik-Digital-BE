from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import EventPemilu, Kandidat, Kampanye, DatumVoting, Voters, Admin

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'nama_lengkap', 'nik', 'address', 'provinsi', 'kota_asal']

class EventPemiluSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventPemilu
        fields = ['election_id', 'nama_pemilu', 'tanggal_mulai', 'tanggal_selesai']

class KandidatSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    election = EventPemiluSerializer()
    
    class Meta:
        model = Kandidat
        fields = ['id', 'user', 'election']

class KampanyeSerializer(serializers.ModelSerializer):
    kandidat = KandidatSerializer()
    
    class Meta:
        model = Kampanye
        fields = ['id', 'kandidat', 'status']

class DatumVotingSerializer(serializers.ModelSerializer):
    voter = UserSerializer()
    kandidat = KandidatSerializer()
    election = EventPemiluSerializer()
    
    class Meta:
        model = DatumVoting
        fields = ['id', 'voter', 'kandidat', 'election', 'timestamp']

class VotersSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    
    class Meta:
        model = Voters
        fields = ['id', 'user', 'has_voted']

class AdminSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    
    class Meta:
        model = Admin
        fields = ['id', 'user']
