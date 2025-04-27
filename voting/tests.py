from django.contrib.auth import get_user_model
from unittest.mock import patch
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from voting.models import Candidate, Vote

CustomUser = get_user_model()  # Pastikan model pengguna Anda diambil dengan benar

class VoteTestCase(APITestCase):

    def setUp(self):
        # Buat pengguna yang valid
        self.user = CustomUser.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="ValidPass123!",
        )
        # Autentikasi pengguna
        self.client.force_authenticate(user=self.user)

        # Buat kandidat untuk pengujian
        self.candidate = Candidate.objects.create(
            name="Kandidat Dummy",
            party=1
        )

    @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    def test_user_can_vote(self, mock_auth, mock_warga):
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Vote.objects.count(), 1)
        self.assertEqual(Vote.objects.first().candidate, self.candidate)

    @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    def test_user_cannot_vote_twice(self, mock_auth, mock_warga):
        self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Anda sudah memberikan suara", response.data["message"])
        self.assertEqual(Vote.objects.count(), 1)

    @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    def test_vote_invalid_candidate(self, mock_auth, mock_warga):
        response = self.client.post(reverse('vote'), {'candidate': 9999})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    def test_vote_missing_candidate_field(self, mock_auth, mock_warga):
        response = self.client.post(reverse('vote'), {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('authentication.permissions.IsVoter.has_permission', return_value=False)
    @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=False)
    def test_unauthenticated_vote(self, mock_auth, mock_warga):
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # broken access control 
    @patch('authentication.permissions.IsVoter.has_permission', return_value=False)
    @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    def test_access_control_restricted_to_voters(self, mock_auth, mock_warga):
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # injection attack
    def test_sql_injection_protection(self):
        with self.assertRaises(Exception): 
            self.client.post(reverse('vote'), {'candidate': "1 OR 1=1"})

    # security misconfiguration
    def test_security_headers(self):
        response = self.client.get(reverse('vote'))
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response['X-Frame-Options'], 'DENY')

    # # Identification and authentication failures
    # def test_jwt_token_tampering(self):
    #     response = self.client.post(reverse('token_obtain_pair'), {
    #         'username': self.user.username,
    #         'password': 'ValidPass123!'
    #     })
    #     self.assertIn('access', response.data, "Token access tidak ditemukan dalam respons")
    #     valid_token = response.data['access']
    #     tampered_token = valid_token[:-1] + 'x'  # Manipulasi token
    #     self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tampered_token}')
    #     response = self.client.get(reverse('vote'))
    #     self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    # @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    # @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    # def test_user_cannot_vote_different_candidate_after_voting(self, mock_auth, mock_warga):
    #     # Buat kandidat kedua
    #     second_candidate = Candidate.objects.create(name="Kandidat Kedua", party=2)
        
    #     # User vote ke kandidat pertama
    #     self.client.post(reverse('vote'), {'candidate': self.candidate.id})

    #     # Coba vote lagi ke kandidat kedua
    #     response = self.client.post(reverse('vote'), {'candidate': second_candidate.id})
    #     self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    #     self.assertIn("Anda sudah memberikan suara", response.data["message"])
    #     self.assertEqual(Vote.objects.count(), 1)

    # @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    # @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    # def test_vote_malformed_payload(self, mock_auth, mock_warga):
    #     # Kirimkan payload aneh
    #     response = self.client.post(reverse('vote'), {'candidate': {"id": 1}})
    #     self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # def test_double_vote_race_condition(self):
    #     from threading import Thread

    #     def vote():
    #         self.client.force_authenticate(user=self.user)
    #         self.client.post(reverse('vote'), {'candidate': self.candidate.id})

    #     # Dua thread mencoba vote bersamaan
    #     thread1 = Thread(target=vote)
    #     thread2 = Thread(target=vote)

    #     thread1.start()
    #     thread2.start()
    #     thread1.join()
    #     thread2.join()

    #     # Tetap harus hanya ada satu vote
    #     self.assertEqual(Vote.objects.count(), 1)

    # @patch('authentication.permissions.IsVoter.has_permission', return_value=True)
    # @patch('rest_framework.permissions.IsAuthenticated.has_permission', return_value=True)
    # def test_vote_inactive_candidate(self, mock_auth, mock_warga):
    #     # Misal kandidat ada field is_active
    #     inactive_candidate = Candidate.objects.create(name="Kandidat Nonaktif", party=3, is_active=False)
        
    #     response = self.client.post(reverse('vote'), {'candidate': inactive_candidate.id})
    #     self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)