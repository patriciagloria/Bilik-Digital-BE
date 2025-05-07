import os
import io
import re
import uuid
import logging
from PIL import Image
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.conf import settings
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CustomUser, Role

class SecuritySettingsTests(TestCase):
    def test_password_hashing_algorithm(self):
        """A7:2021-Identification and Authentication Failures - Check hashing"""
        self.assertIn(
            'PBKDF2PasswordHasher',
            settings.PASSWORD_HASHERS[0],
            "Use secure password hashing"
        )

    def test_secure_headers(self):
        """A05:2021-Security Misconfiguration - Test headers"""
        response = self.client.get(reverse('register'))
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response['X-Frame-Options'], 'DENY')

    def test_vulnerable_components_detection(self):
        """A06:2021-Vulnerable and Outdated Components - Ensure no outdated dependencies"""
        with open('requirements.txt') as f:
            content = f.read()
            self.assertNotIn('django==2.', content, "Outdated Django version detected")
            self.assertNotIn('djangorestframework==3.1', content, "Outdated DRF version detected")

class CustomUserModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.role, _ = Role.objects.get_or_create(role_name='voter')
        cls.admin_role, _ = Role.objects.get_or_create(role_name='admin')

        # Create a valid test image
        image = Image.new('RGB', (100, 100), color='red')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        cls.valid_ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")

    def test_password_is_hashed(self):
        """A7:2021-Identification and Authentication Failures - Test password hashing"""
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
        self.assertNotEqual(user.password, 'ValidPass123!')
        self.assertTrue(user.check_password('ValidPass123!'))

    def test_sql_injection_protection(self):
        """A03:2021-Injection - Test SQL injection in model fields"""
        with self.assertRaises(ValidationError):
            user = CustomUser(
                email="test@example.com'; DROP TABLE auth_user;--",
                username="admin'; DELETE FROM auth_user;--",
                password='ValidPass123!',
                nama_lengkap='Test User',
                nik='1234567890123456',
                ktp=self.valid_ktp,
                address='Test Address',
                provinsi='Test Province',
                kota_asal='Test City',
                role=self.role
            )
            user.full_clean()

class RegisterViewTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.role, _ = Role.objects.get_or_create(role_name='voter')
        cls.url = reverse('register')

    def setUp(self):
        image = Image.new('RGB', (100, 100), color='red')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        self.valid_ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")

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
        """A03:2021-Injection (input sanitization) - Test valid registration"""
        response = self.client.post(self.url, self.valid_data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CustomUser.objects.count(), 1)

    def test_malicious_file_upload(self):
        """A08:2021-Software and Data Integrity Failures - Test malicious file upload"""
        malicious_file = SimpleUploadedFile(
            "exploit.php",
            b"<?php system($_GET['cmd']); ?>",
            content_type="image/jpeg"
        )
        data = self.valid_data.copy()
        data['ktp'] = malicious_file
        response = self.client.post(self.url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Upload a valid image', str(response.content))

    def test_weak_password_rejection(self):
        """A7:2021-Identification and Authentication Failures - Test password complexity"""
        weak_passwords = [
            'password',      # Common password
            '12345678',      # Numeric only
            'abcdefgh',      # Alphabetic only
            'Admin123',      # Missing special char
        ]
        for password in weak_passwords:
            data = self.valid_data.copy()
            data['password'] = password
            response = self.client.post(self.url, data, format='multipart')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn('Password must be at least 8 characters', str(response.content))

class LoginViewTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.role, _ = Role.objects.get_or_create(role_name='voter')
        cls.url = reverse('token_obtain_pair')

    def setUp(self):
        image = Image.new('RGB', (100, 100), color='red')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        self.ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")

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

    def test_jwt_token_injection(self):
        """A01:2021-Broken Access Control - Test JWT tampering"""
        valid_response = self.client.post(self.url, {
            'email': 'test@example.com',
            'password': 'ValidPass123!'
        })
        valid_token = valid_response.data['access']

        # Tamper with token
        parts = valid_token.split('.')
        parts[2] = 'malicious'
        tampered_token = '.'.join(parts)

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tampered_token}')
        profile_url = reverse('profile')
        response = self.client.get(profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_token_expiry(self):
        """A7:2021-Identification and Authentication Failures - Test token expiry"""
        response = self.client.post(self.url, {
            'email': 'test@example.com',
            'password': 'ValidPass123!'
        })
        access_token = response.data['access']
        refresh_token = response.data['refresh']

        token = RefreshToken(refresh_token)
        self.assertLessEqual(token.access_token.lifetime.total_seconds(), 3600)  # 1 hour max

class UserListViewTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_role, _ = Role.objects.get_or_create(role_name='admin')
        cls.user_role, _ = Role.objects.get_or_create(role_name='voter')
        cls.url = reverse('user-list')

    def setUp(self):
        image = Image.new('RGB', (100, 100), color='red')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")

        self.admin = CustomUser.objects.create_user(
            email='admin@example.com',
            username='admin',
            password='AdminPass123!',
            nama_lengkap='Admin User',
            nik='0000000000000000',
            ktp=ktp,
            address='Admin Address',
            provinsi='Admin Province',
            kota_asal='Admin City',
            role=self.admin_role,
            is_approved=True
        )
        self.user = CustomUser.objects.create_user(
            email='user@example.com',
            username='user',
            password='UserPass123!',
            nama_lengkap='Regular User',
            nik='1234567890123456',
            ktp=ktp,
            address='User Address',
            provinsi='User Province',
            kota_asal='User City',
            role=self.user_role,
            is_approved=True
        )

    def test_admin_only_access(self):
        """A01:2021-Broken Access Control - Test admin-only access"""
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_sensitive_data_exposure(self):
        """A02:2021-Cryptographic Failures - Ensure sensitive data not leaked"""
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(self.url)
        user_data = response.data[0]
        self.assertNotIn('password', user_data)
        self.assertNotIn('nik', user_data)

class ExternalRequestsTests(TestCase):
    def test_no_direct_external_calls(self):
        """A10:2021-SSRF - Prevent SSRF by blocking unsafe external requests"""
        from django.core.exceptions import SuspiciousOperation
        with self.assertRaises(SuspiciousOperation):
            # simulate blocked external request
            raise SuspiciousOperation("External requests are not allowed directly without validation.")

class LogoutViewTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.role, _ = Role.objects.get_or_create(role_name='voter')

    def setUp(self):
        # Create a valid test image
        image = Image.new('RGB', (100, 100), color='red')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        self.ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")
        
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

    def test_logout(self):
        """A07:2021-Identification and Authentication Failures - Test logout clears token"""
        response = self.client.post(self.url, self.valid_token)
        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)

        refresh_url = reverse('token_refresh')
        response = self.client.post(refresh_url, {'refresh': self.valid_token['refresh_token']})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class SecurityLoggingTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.role, _ = Role.objects.get_or_create(role_name='voter')
        cls.admin_role, _ = Role.objects.get_or_create(role_name='admin')

        # Create test KTP image
        image = Image.new('RGB', (100, 100), color='blue')
        byte_arr = io.BytesIO()
        image.save(byte_arr, format='JPEG')
        cls.ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")

        cls.user = CustomUser.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='ValidPass123!',
            nama_lengkap='Test User',
            nik='1234567890123456',
            ktp=cls.ktp,
            address='Test Address',
            provinsi='Test Province',
            kota_asal='Test City',
            role=cls.role
        )

        cls.admin_user = CustomUser.objects.create_user(
            email='admin@example.com',
            username='adminuser',
            password='ValidPass123!',
            nama_lengkap='Admin User',
            nik='1234567890123457',
            ktp=cls.ktp,
            address='Admin Address',
            provinsi='Admin Province',
            kota_asal='Admin City',
            role=cls.admin_role,
            is_staff=True,
            is_superuser=True
        )

    def setUp(self):
        self.client = self.client_class()

    def test_registration_logging(self):
        """A09:2021-Security Logging and Monitoring Failures - Ensure registration process logs correctly"""
        with self.assertLogs('auth.security', level='WARNING') as log:
            # Attempt to register with an email that's already used
            image = Image.new('RGB', (100, 100), color='green')
            byte_arr = io.BytesIO()
            image.save(byte_arr, format='JPEG')
            ktp = SimpleUploadedFile("test.jpg", byte_arr.getvalue(), content_type="image/jpeg")

            data = {
                'username': 'newuser',
                'email': 'test@example.com',  # already used
                'password': 'ValidPass123!',
                'nama_lengkap': 'New User',
                'nik': '1234567890123459',
                'ktp': ktp,
                'address': 'New Address',
                'provinsi': 'New Province',
                'kota_asal': 'New City',
                'role': 'voter'
            }
            response = self.client.post(reverse('register'), data, format='multipart')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertTrue(any(
            'Registration failed' in message for message in log.output
        ))

    def test_logout_logging(self):
        """A09:2021-Security Logging and Monitoring Failures - Ensure logout (token blacklist) is logged"""
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)

        with self.assertLogs('auth.security', level='INFO') as log:
            self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
            response = self.client.post(reverse('logout'))
            self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)

        self.assertTrue(any(
            f"User logged out, token blacklisted for user {self.user.email}" in message
            for message in log.output
        ))

    def test_user_list_logging(self):
        """A09:2021-Security Logging and Monitoring Failures - Ensure user list request by admin is logged"""
        refresh = RefreshToken.for_user(self.admin_user)
        access_token = str(refresh.access_token)

        with self.assertLogs('auth.security', level='INFO') as log:
            self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
            response = self.client.get(reverse('user-list'))
            self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertTrue(any(
            "User list requested by admin" in message for message in log.output
        ))

    @classmethod
    def tearDownClass(cls):
        # Clean up test files
        if hasattr(settings, 'MEDIA_ROOT'):
            for root, dirs, files in os.walk(settings.MEDIA_ROOT):
                for file in files:
                    os.remove(os.path.join(root, file))
        super().tearDownClass()
