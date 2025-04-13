from django.forms import ValidationError
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
import uuid
import re
from .models import CustomUser, Role
from .authentication import EmailAuthenticationBackend
from rest_framework_simplejwt.tokens import RefreshToken

# Create your tests here.

class CustomUserModelTests(TestCase):
    def setUp(self):
        self.role = Role.objects.create(role_name='voter')
        self.valid_ktp = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")

    def test_user_creation_valid_data(self):
        user = CustomUser.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='ValidPass123!',
            nama_lengkap='Test User',
            nik='1234567890123456',
            ktp=self.valid_ktp,
            address='Test Address',
            provinsi='Test Province',
            kota_asal='Test City',
            role=self.role
        )
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('ValidPass123!'))

    def test_nik_validation(self):
        # Create a user instance with invalid NIK
        user = CustomUser(
            email='invalid@example.com',
            username='invaliduser',
            password='ValidPass123!',
            nama_lengkap='Invalid User',
            nik='invalid_nik',  # Invalid NIK
            ktp=self.valid_ktp,
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.role
        )
        
        with self.assertRaises(ValidationError) as context:
            user.full_clean()
            
        # Verify the specific NIK validation error
        self.assertIn('nik', context.exception.error_dict)
        self.assertIn('NIK must be exactly 16 digits.', context.exception.messages)

class RegisterViewTests(APITestCase):
    def setUp(self):
        self.role = Role.objects.create(role_name='voter')
        self.url = reverse('register')
        self.valid_ktp = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")
        
        self.valid_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'ValidPass123!',
            'nama_lengkap': 'Test User',
            'nik': '1234567890123456',
            'ktp': self.valid_ktp,
            'address': 'Test Address',
            'provinsi': 'Test Province',
            'kota_asal': 'Test City',
            'role': 'voter'
        }

    def test_register_success(self):
        response = self.client.post(self.url, self.valid_data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CustomUser.objects.count(), 1)

    def test_register_duplicate_email(self):
        CustomUser.objects.create_user(
            email='test@example.com',
            username='existinguser',
            password='ValidPass123!',
            nama_lengkap='Existing User',
            nik='1111111111111111',
            ktp=self.valid_ktp,
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.role
        )
        response = self.client.post(self.url, self.valid_data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class LoginViewTests(APITestCase):
    def setUp(self):
        self.role = Role.objects.create(role_name='voter')
        self.ktp = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")
        self.user = CustomUser.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='ValidPass123!',
            nama_lengkap='Test User',
            nik='1234567890123456',
            ktp=self.ktp,
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.role
        )
        self.url = reverse('token_obtain_pair')

    def test_login_success(self):
        response = self.client.post(self.url, {'email': 'test@example.com', 'password': 'ValidPass123!'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_login_invalid_credentials(self):
        response = self.client.post(self.url, {'email': 'test@example.com', 'password': 'wrong'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class UserProfileViewTests(APITestCase):
    def setUp(self):
        self.role = Role.objects.create(role_name='voter')
        self.ktp = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")
        self.user = CustomUser.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='ValidPass123!',
            nama_lengkap='Test User',
            nik='1234567890123456',
            ktp=self.ktp,
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.role
        )
        self.client.force_authenticate(user=self.user)
        self.url = reverse('profile')

    def test_authenticated_access(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'test@example.com')

    def test_unauthenticated_access(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class LogoutViewTests(APITestCase):
    def setUp(self):
        self.role = Role.objects.create(role_name='voter')
        self.ktp = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")
        self.user = CustomUser.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='ValidPass123!',
            nama_lengkap='Test User',
            nik='1234567890123456',
            ktp=self.ktp,
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.role
        )
        self.client.force_authenticate(user=self.user)
        self.url = reverse('logout')
        refresh = RefreshToken.for_user(self.user)
        self.valid_token = {'refresh_token': str(refresh)}

    def test_logout_success(self):
        response = self.client.post(self.url, self.valid_token)
        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)

class EmailAuthenticationBackendTests(TestCase):
    def setUp(self):
        self.role = Role.objects.create(role_name='voter')
        self.ktp = SimpleUploadedFile("test.jpg", b"file_content", content_type="image/jpeg")
        self.user = CustomUser.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='ValidPass123!',
            nama_lengkap='Test User',
            nik='1234567890123456',
            ktp=self.ktp,
            address='Address',
            provinsi='Province',
            kota_asal='City',
            role=self.role
        )
        self.backend = EmailAuthenticationBackend()

    def test_authenticate_valid_credentials(self):
        user = self.backend.authenticate(None, email='test@example.com', password='ValidPass123!')
        self.assertEqual(user, self.user)

    def test_authenticate_invalid_credentials(self):
        user = self.backend.authenticate(None, email='test@example.com', password='wrong')
        self.assertIsNone(user)
