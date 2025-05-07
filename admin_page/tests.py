import json
from django.forms import ValidationError
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.db import IntegrityError
from authentication.models import CustomUser, Role
from .models import Election, Candidate, Voter, Vote, Campaign
from django.core.files.uploadedfile import SimpleUploadedFile
import uuid


class ElectionModelTests(TestCase):
    def setUp(self):
        self.election = Election.objects.create(
            name="General Election 2025",
            date=timezone.now().date(),
            status="Upcoming"
        )
    
    def test_election_creation(self):
        self.assertEqual(self.election.name, "General Election 2025")
        self.assertEqual(self.election.status, "Upcoming")
        
    def test_election_str_representation(self):
        self.assertEqual(str(self.election), "General Election 2025")

    def test_election_status_choices(self):
        election = Election(
            name="Invalid Election",
            date=timezone.now().date(),
            status="Invalid Status"
        )
        with self.assertRaises(ValidationError):
            election.full_clean()
            election.save()


class CandidateModelTests(TestCase):
    def setUp(self):
        self.role, _ = Role.objects.get_or_create(role_name="kandidat")
        self.user = CustomUser.objects.create_user(
            email="test1@example.com",
            username="testuser1",
            password="testpass",
            nama_lengkap="John Doe",
            nik="1234567890127451",
            address="Jl. Test 1",
            provinsi="Jawa Barat",
            kota_asal="Bandung",
            role=self.role,
        )
        self.candidate = Candidate.objects.create(
            user=self.user,
            party="Democratic Party",
            status="Verified"
        )
    
    def test_candidate_creation(self):
        self.assertEqual(self.candidate.party, "Democratic Party")
        self.assertEqual(self.candidate.status, "Verified")
        self.assertEqual(self.candidate.user.nama_lengkap, "John Doe")
        
    def test_candidate_str_representation(self):
        self.assertEqual(str(self.candidate), "John Doe - Democratic Party")
        
    def test_candidate_default_status(self):
        user2 = CustomUser.objects.create(
            username="candidate2",
            email="candidate2@example.com",
            nama_lengkap="Jane Smith",
            role=self.role
        )
        candidate2 = Candidate.objects.create(
            user=user2,
            party="Republican Party"
        )
        self.assertEqual(candidate2.status, "Pending")


class VoterModelTests(TestCase):
    def setUp(self):
        self.role, _ = Role.objects.get_or_create(role_name="voter")
        self.user = CustomUser.objects.create_user(
            email="alice1@example.com",
            username="alice1",
            password="testpass",
            nama_lengkap="Alice Brown",
            nik="1234567890123450",
            address="Bandung",
            provinsi="Jawa Barat",
            kota_asal="Bandung",
            role=self.role
        )
        self.voter = Voter.objects.create(
            user=self.user,
            status="Verified"
        )
    
    def test_voter_creation(self):
        self.assertEqual(self.voter.status, "Verified")
        self.assertEqual(self.voter.user.nama_lengkap, "Alice Brown")
        
    def test_voter_str_representation(self):
        self.assertEqual(str(self.voter), "Alice Brown - Verified")
        
    def test_voter_default_status(self):
        user2 = CustomUser.objects.create(
            username="voter2",
            email="voter2@example.com",
            nama_lengkap="Bob Johnson",
            role=self.role
        )
        voter2 = Voter.objects.create(user=user2)
        self.assertEqual(voter2.status, "Pending")


class VoteModelTests(TestCase):
    def setUp(self):
        self.election = Election.objects.create(
            name="General Election 2025",
            date=timezone.now().date(),
            status="Ongoing"
        )
        self.candidate_role, _ = Role.objects.get_or_create(role_name="kandidat")
        self.voter_role, _     = Role.objects.get_or_create(role_name="voter")

        self.candidate_user = CustomUser.objects.create_user(
            username="candidate1",
            email="candidate1@example.com",
            password="testpass",
            nama_lengkap="John Doe",
            nik="1234567890123456",
            ktp=SimpleUploadedFile("ktp1.jpg", b"dummycontent"),
            address="Jl. Merdeka No.1",
            provinsi="Jawa Barat",
            kota_asal="Bandung",
            role=self.candidate_role,
            is_approved=True
        )
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            party="Democratic Party",
            status="Verified"
        )
        self.voter_user = CustomUser.objects.create_user(
            username="voter1",
            email="voter1@example.com",
            nama_lengkap="Alice Brown",
            role=self.voter_role
        )
        self.voter = Voter.objects.create(
            user=self.voter_user,
            status="Verified"
        )
        self.vote = Vote.objects.create(
            voter=self.voter,
            election=self.election,
            candidate=self.candidate
        )
    
    def test_vote_creation(self):
        self.assertEqual(self.vote.voter, self.voter)
        self.assertEqual(self.vote.election, self.election)
        self.assertEqual(self.vote.candidate, self.candidate)
        
    def test_vote_str_representation(self):
        self.assertEqual(str(self.vote), "Vote by Alice Brown in General Election 2025")
        
    def test_unique_voter_election_constraint(self):
        with self.assertRaises(IntegrityError):
            Vote.objects.create(
                voter=self.voter,
                election=self.election,
                candidate=self.candidate
            )


class CampaignModelTests(TestCase):
    def setUp(self):
        self.role, _ = Role.objects.get_or_create(role_name="kandidat")
        self.candidate_user = CustomUser.objects.create(
            username="candidate1",
            email="candidate1@example.com",
            nama_lengkap="John Doe",
            role=self.role
        )
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            party="Democratic Party",
            status="Verified"
        )
        self.campaign = Campaign.objects.create(
            candidate=self.candidate,
            content="Vote for better policies and future!",
            status="Approved"
        )
    
    def test_campaign_creation(self):
        self.assertEqual(self.campaign.candidate, self.candidate)
        self.assertEqual(self.campaign.content, "Vote for better policies and future!")
        self.assertEqual(self.campaign.status, "Approved")
        
    def test_campaign_str_representation(self):
        self.assertEqual(str(self.campaign), "Campaign by John Doe")
        
    def test_campaign_default_status(self):
        campaign2 = Campaign.objects.create(
            candidate=self.candidate,
            content="Another campaign message"
        )
        self.assertEqual(campaign2.status, "Pending")


class VoteViewSetTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.election = Election.objects.create(
            name="Election 2025",
            date=timezone.now().date(),
            status="Ongoing"
        )
        self.candidate_role, _ = Role.objects.get_or_create(role_name="kandidat")
        self.voter_role, _     = Role.objects.get_or_create(role_name="voter")

        self.candidate_user = CustomUser.objects.create_user(
            username="cand_api",
            email="cand@api.com",
            password="testpass",
            nama_lengkap="Candidate API",
            nik="1234567890129991",
            role=self.candidate_role,
            is_approved=True
        )
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            party="API Party",
            status="Verified"
        )
        self.voter_user = CustomUser.objects.create_user(
            username="voter_api",
            email="voter@api.com",
            password="testpass",
            nama_lengkap="Voter API",
            nik="1234567890129992",
            role=self.voter_role
        )
        self.voter = Voter.objects.create(
            user=self.voter_user,
            status="Verified"
        )


class AdminViewTestCase(APITestCase):
    def setUp(self):
        self.role_admin, _ = Role.objects.get_or_create(role_name="admin")
        self.admin_user = CustomUser.objects.create_superuser(
            email="admin@example.com",
            username="admin",
            password="adminpass",
            role=self.role_admin,
            nama_lengkap="Admin",
            is_staff=True,
            is_superuser=True
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.admin_user)
        self.election = Election.objects.create(
            name="Election 2025",
            date=timezone.now().date(),
            status="Upcoming"
        )

    def test_get_election_list(self):
        url = reverse('election-list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_voting_distribution(self):
        url = reverse('election-voting-distribution', args=[self.election.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("labels", resp.data)
        self.assertIn("data", resp.data)

    def test_dashboard_stats(self):
        url = reverse('dashboard-stats')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("elections", resp.data)


class CandidateActionTests(APITestCase):
    def setUp(self):
        self.role_admin, _     = Role.objects.get_or_create(role_name="admin")
        self.role_candidate, _ = Role.objects.get_or_create(role_name="kandidat")
        self.admin_user = CustomUser.objects.create_superuser(
            email="admin2@example.com",
            username="admin2",
            password="adminpass",
            role=self.role_admin,
            nik="1234567890000001",
            nama_lengkap="Admin 2"
        )
        self.candidate_user = CustomUser.objects.create_user(
            email="cand@example.com",
            username="cand",
            password="testpass",
            nama_lengkap="Cand Name",
            role=self.role_candidate,
            nik="1234567890000002"
        )
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            party="Party A"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.admin_user)

    def test_approve_candidate(self):
        url = reverse('candidate-approve', args=[self.candidate.id])
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.candidate.refresh_from_db()
        self.assertEqual(self.candidate.status, "Verified")

    def test_reject_candidate(self):
        url = reverse('candidate-reject', args=[self.candidate.id])
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.candidate.refresh_from_db()
        self.assertEqual(self.candidate.status, "Rejected")


@override_settings(REST_FRAMEWORK={
    'DEFAULT_THROTTLE_CLASSES': [
        'admin_page.throttles.AdminActionThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'admin_actions': '2/minute',
    }
})
class SecurityTestCase(APITestCase):
    def setUp(self):
        self.role_admin, _ = Role.objects.get_or_create(role_name="admin")
        self.admin_user = CustomUser.objects.create_superuser(
            email="admin@example.com",
            username="admin",
            password="adminpass",
            role=self.role_admin,
            nama_lengkap="Admin",
            is_staff=True
        )
        self.role_voter, _ = Role.objects.get_or_create(role_name="voter")
        self.voter_user = CustomUser.objects.create_user(
            email="voter@example.com",
            username="voter",
            password="voterpass",
            role=self.role_voter,
            nama_lengkap="Voter",
            nik=str(uuid.uuid4().int)[:16]
        )
        self.client = APIClient()

    def test_unauthenticated_access(self):
        url = reverse('election-list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unauthorized_access(self):
        self.client.force_authenticate(user=self.voter_user)
        url = reverse('election-list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_debug_urls(self):
        from django.urls import get_resolver
        resolver = get_resolver()
        patterns = [
            f"{name}: {route[0][0][0]}"
            for name, route in resolver.reverse_dict.items()
            if isinstance(name, str)
        ]
        print("\n".join(sorted(patterns)))
        self.assertTrue(True)

    def test_throttling(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('election-list')
        r1 = self.client.get(url)
        r2 = self.client.get(url)
        r3 = self.client.get(url)
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r3.status_code, 429)
