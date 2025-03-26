import re
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator

# Create your models here.

# Validasi NIK (harus 16 digit angka)
def validate_nik(value):
    if not re.match(r'^\d{16}$', value):
        raise ValidationError('NIK must be exactly 16 digits.')

# Validasi Password (minimal 8 karakter, 1 huruf besar, 1 angka, 1 karakter spesial)
def validate_password(value):
    if not re.match(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$', value):
        raise ValidationError('Password must be at least 8 characters, include one uppercase, one number, and one special character.')

# Validasi Nama Lengkap (hanya huruf dan spasi, minimal 3 karakter)
def validate_nama(value):
    if not re.match(r'^[A-Za-z\s]{3,255}$', value):
        raise ValidationError('Nama lengkap harus hanya mengandung huruf dan spasi, minimal 3 karakter.')

# Validasi Email (opsional: bisa menambahkan aturan domain tertentu)
def validate_email(value):
    email_validator = EmailValidator()
    email_validator(value)
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', value):
        raise ValidationError('Format email tidak valid.')

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('warga', 'Warga Negara Biasa'),
        ('kandidat', 'Kandidat'),
    )

    user_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nama_lengkap = models.CharField(max_length=255, validators=[validate_nama])
    email = models.EmailField(unique=True, validators=[validate_email])
    ktp = models.ImageField(upload_to='ktp/', null=False, blank=False)
    nik = models.CharField(max_length=16, unique=True, validators=[validate_nik])
    address = models.TextField()
    provinsi = models.CharField(max_length=100)
    kota_asal = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='warga')
    is_approved = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nama_lengkap', 'nik', 'address', 'provinsi', 'kota_asal']

    def __str__(self):
        return f"{self.email} - {self.nama_lengkap} - {self.role}"
