import re
import uuid
import os
from django.conf import settings
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from django.contrib.auth.base_user import BaseUserManager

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

# Validasi Username (hanya boleh huruf, angka, underscore, 3-30 karakter)
def validate_username(value):
    if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
        raise ValidationError('Username can only contain letters, numbers, and underscores, and must be 3-30 characters long.')
    
def validate_ktp(value):
    """Custom KTP validator that's skipped for admins during model validation"""
    if not value and not getattr(settings, 'SKIP_KTP_VALIDATION', False):
        raise ValidationError('KTP is required for non-admin users')

class Role(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('kandidat', 'Kandidat'),
        ('voter', 'Voter'),
    ]
    role_id = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=20, choices=ROLE_CHOICES, unique=True)

    def __str__(self):
        return self.role_name

class CustomUserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        """Create and save a regular user with KTP validation"""
        if not extra_fields.get('role'):
            extra_fields.setdefault('role', Role.objects.get(role_name='voter'))
        
        user = self.model(
            username=username,
            email=self.normalize_email(email),
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password, **extra_fields):
        """Bypass KTP and auto-approve for admins"""
        admin_role = Role.objects.get(role_name='admin')
        
        extra_fields.update({
            'role': admin_role,
            'is_staff': True,
            'is_superuser': True,
            'is_approved': True,
            'nik': extra_fields.get('nik', '0000000000000000'),
            'nama_lengkap': extra_fields.get('nama_lengkap', 'System Admin'),
        })

        setattr(settings, 'SKIP_KTP_VALIDATION', True)
        user = self.create_user(username, email, password, **extra_fields)
        setattr(settings, 'SKIP_KTP_VALIDATION', False)
        
        return user

class CustomUser(AbstractUser):

    user_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        db_column='id'
    )
    username = models.CharField(max_length=150, unique=True, validators=[validate_username])
    nama_lengkap = models.CharField(max_length=255, validators=[validate_nama])
    email = models.EmailField(unique=True, validators=[validate_email])
    ktp = models.ImageField(
        upload_to='ktp/',
        null=True,  # Allow null for admins
        blank=True,  # Allow blank in forms
        validators=[validate_ktp]
    )
    nik = models.CharField(max_length=16, unique=True, validators=[validate_nik])
    address = models.TextField()
    provinsi = models.CharField(max_length=100)
    kota_asal = models.CharField(max_length=100)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='users')
    is_approved = models.BooleanField(default=False)

    objects = CustomUserManager()

    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        related_name="customuser_groups",
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        related_name="customuser_permissions",
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'nama_lengkap', 'nik', 'address', 'provinsi', 'kota_asal']

    class Meta:
        db_table = 'auth_user'  # Maintains admin compatibility
        swappable = 'AUTH_USER_MODEL'

    def get_admin_log_entries(self):
        """Helper method for admin interface"""
        from django.contrib.admin.models import LogEntry
        return LogEntry.objects.filter(user_id=str(self.pk))

    def clean(self):
        """Role-based validation"""
        if self.role.role_name != 'admin' and not self.ktp:
            raise ValidationError({'ktp': 'KTP is required for non-admin users'})

    def save(self, *args, **kwargs):
        """Auto-approve admins and handle KTP"""
        if self.role.role_name == 'admin':
            self.is_approved = True
            if not self.ktp:  # Clear KTP if somehow set
                self.ktp = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.role.role_name})"
