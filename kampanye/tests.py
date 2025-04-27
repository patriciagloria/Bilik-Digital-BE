from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from django.core.files.uploadedfile import SimpleUploadedFile
from authentication.models import CustomUser, Role
from kampanye.models import Campaign
from rest_framework_simplejwt.tokens import RefreshToken
from PIL import Image
import io

class CampaignTests(APITestCase):
    
    @classmethod
    def setUpTestData(cls):
        cls.kandidat_role = Role.objects.get_or_create(role_name='kandidat')[0]
        cls.admin_role = Role.objects.get_or_create(role_name='admin')[0]
        cls.voter_role = Role.objects.get_or_create(role_name='voter')[0]

    def setUp(self):
        # Create users
        self.kandidat = CustomUser.objects.create_user(
            username='kandidatuser',
            email='kandidat@example.com',
            password='ValidPass123!',
            nama_lengkap='Kandidat User',
            nik='1111111111111111',
            ktp=self.generate_test_image(),
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.kandidat_role,
            is_approved=True
        )
        self.admin = CustomUser.objects.create_user(
            username='adminuser',
            email='admin@example.com',
            password='ValidPass123!',
            nama_lengkap='Admin User',
            nik='2222222222222222',
            ktp=self.generate_test_image(),
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.admin_role,
            is_approved=True,
            is_staff=True,
            is_superuser=True
        )
        self.voter = CustomUser.objects.create_user(
            username='voteruser',
            email='voter@example.com',
            password='ValidPass123!',
            nama_lengkap='Voter User',
            nik='3333333333333333',
            ktp=self.generate_test_image(),
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.voter_role,
            is_approved=True
        )

        # Get tokens
        self.kandidat_token = self.get_token(self.kandidat)
        self.admin_token = self.get_token(self.admin)
        self.voter_token = self.get_token(self.voter)

        # API Endpoint
        self.url = '/api/kampanye/'

    def generate_test_image(self):
        image = Image.new('RGB', (100, 100), color='blue')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        return SimpleUploadedFile('test.jpg', byte_arr.getvalue(), content_type='image/jpeg')

    def get_token(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    def test_kandidat_create_campaign_success(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.kandidat_token}')
        data = {
            "visi": "Visi Kandidat",
            "misi": "Misi Kandidat",
            "materi": self.generate_test_image(),
        }
        response = self.client.post(self.url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Campaign.objects.count(), 1)
        self.assertEqual(Campaign.objects.first().kandidat, self.kandidat)

    def test_voter_cannot_create_campaign(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.voter_token}')
        data = {
            "visi": "Visi Salah",
            "misi": "Misi Salah",
            "materi": self.generate_test_image(),
        }
        response = self.client.post(self.url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_anyone_can_read_campaign_list(self):
        Campaign.objects.create(kandidat=self.kandidat, visi='Visi', misi='Misi', materi=self.generate_test_image())
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_can_update_campaign(self):
        campaign = Campaign.objects.create(kandidat=self.kandidat, visi='Old Visi', misi='Old Misi', materi=self.generate_test_image())
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        new_data = {"visi": "Updated Visi"}
        response = self.client.patch(f'{self.url}{campaign.id}/', new_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Campaign.objects.first().is_verified)  # Update otomatis unverify

    def test_kandidat_cannot_update_campaign(self):
        campaign = Campaign.objects.create(kandidat=self.kandidat, visi='Visi', misi='Misi', materi=self.generate_test_image())
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.kandidat_token}')
        response = self.client.patch(f'{self.url}{campaign.id}/', {"visi": "Changed"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_soft_delete_campaign_by_kandidat(self):
        campaign = Campaign.objects.create(kandidat=self.kandidat, visi='Visi', misi='Misi', materi=self.generate_test_image())
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.kandidat_token}')
        response = self.client.delete(f'{self.url}{campaign.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_soft_delete_campaign_by_admin(self):
        campaign = Campaign.objects.create(kandidat=self.kandidat, visi='Visi', misi='Misi', materi=self.generate_test_image())
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete(f'{self.url}{campaign.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(Campaign.objects.get(id=campaign.id).is_deleted)

    def test_serializer_nama_kandidat_field(self):
        campaign = Campaign.objects.create(kandidat=self.kandidat, visi='Visi', misi='Misi', materi=self.generate_test_image())
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.get(f'{self.url}{campaign.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nama_kandidat'], self.kandidat.nama_lengkap)

    def test_deleted_campaign_not_shown_in_list(self):
        campaign = Campaign.objects.create(kandidat=self.kandidat, visi='Visi', misi='Misi', materi=self.generate_test_image(), is_deleted=True)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)