from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from authentication.models import CustomUser, Role
from .models import Candidate, Vote

class VoteTestCase(APITestCase):
    def setUp(self):
        # Buat role dan user voter
        self.role = Role.objects.create(role_name='voter')  # bukan 'voter', harus sesuai yg kamu pakai
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='testpass',
            role=self.role
        )

        # Buat kandidat
        self.candidate = Candidate.objects.create(name="John Doe", party=1)

        # Login pakai JWT dan simpan token
        response = self.client.post(reverse('token_obtain_pair'), {
            'email': 'testuser@example.com',
            'password': 'testpass'
        })
        self.assertEqual(response.status_code, 200)
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)

    def test_user_can_vote(self):
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Vote.objects.count(), 1)
        self.assertEqual(Vote.objects.first().candidate, self.candidate)
        print("DEBUG RESPONSE:", response.status_code, response.data)


    def test_user_cannot_vote_twice(self):
        self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Anda sudah memberikan suara", response.data["message"])
        self.assertEqual(Vote.objects.count(), 1)
        print("DEBUG RESPONSE:", response.status_code, response.data)

    def test_vote_invalid_candidate(self):
        response = self.client.post(reverse('vote'), {'candidate': 9999})  # ID tidak ada
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_vote_missing_candidate_field(self):
        response = self.client.post(reverse('vote'), {})  # field kosong
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthenticated_vote(self):
        self.client.credentials()  # hapus token
        response = self.client.post(reverse('vote'), {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


