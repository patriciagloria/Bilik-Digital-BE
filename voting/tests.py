from django.test import TestCase

# Create your tests here.
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Candidate, Vote

class VoteTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.login(username='testuser', password='testpass')
        self.candidate = Candidate.objects.create(name="John Doe", party="Independent")

    def test_user_can_vote(self):
        response = self.client.post('/vote/', {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_cannot_vote_twice(self):
        self.client.post('/vote/', {'candidate': self.candidate.id})
        response = self.client.post('/vote/', {'candidate': self.candidate.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

