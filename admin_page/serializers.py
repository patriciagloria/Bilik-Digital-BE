# from rest_framework import serializers
# from authentication.models import CustomUser
# from kampanye.models import Campaign
# from .models import AdminPage, CampaignReview

# class AdminPageSerializer(serializers.ModelSerializer):
#     user = serializers.StringRelatedField()  # Menampilkan nama lengkap admin

#     class Meta:
#         model = AdminPage
#         fields = ['id', 'user']

# class CampaignReviewSerializer(serializers.ModelSerializer):
#     campaign = serializers.StringRelatedField()  # Menampilkan ID/nama kampanye
#     reviewed_by = AdminPageSerializer(read_only=True)  # Menampilkan info admin yang mereview

#     class Meta:
#         model = CampaignReview
#         fields = ['id', 'campaign', 'reviewed_by', 'review_notes', 'is_approved', 'reviewed_at']
# elections/serializers.py
from rest_framework import serializers
from .models import Election, Candidate, Campaign, Voter, Vote
from authentication.models import CustomUser

class ElectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Election
        fields = '__all__'

class CandidateSerializer(serializers.ModelSerializer):
    nama_lengkap = serializers.CharField(source='user.nama_lengkap', read_only=True)
    nik = serializers.CharField(source='user.nik', read_only=True)
    
    class Meta:
        model = Candidate
        fields = ['id', 'user', 'nama_lengkap', 'nik', 'party', 'status']
        extra_kwargs = {
            'user': {'write_only': True}
        }

class CampaignSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='candidate.user.nama_lengkap', read_only=True)
    party = serializers.CharField(source='candidate.party', read_only=True)
    
    class Meta:
        model = Campaign
        fields = ['id', 'candidate', 'candidate_name', 'party', 'content', 'status', 'created_at']

class VoterSerializer(serializers.ModelSerializer):
    nama_lengkap = serializers.CharField(source='user.nama_lengkap', read_only=True)
    nik = serializers.CharField(source='user.nik', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    address = serializers.CharField(source='user.address', read_only=True)
    provinsi = serializers.CharField(source='user.provinsi', read_only=True)
    kota_asal = serializers.CharField(source='user.kota_asal', read_only=True)
    
    class Meta:
        model = Voter
        fields = ['id', 'user', 'nama_lengkap', 'nik', 'email', 'address', 'provinsi', 'kota_asal', 'status', 'verification_date']
        extra_kwargs = {
            'user': {'write_only': True}
        }

class VoteSerializer(serializers.ModelSerializer):
    voter_name = serializers.CharField(source='voter.user.nama_lengkap', read_only=True)
    candidate_name = serializers.CharField(source='candidate.user.nama_lengkap', read_only=True)
    election_name = serializers.CharField(source='election.name', read_only=True)
    
    class Meta:
        model = Vote
        fields = ['id', 'voter', 'voter_name', 'election', 'election_name', 'candidate', 'candidate_name', 'timestamp']