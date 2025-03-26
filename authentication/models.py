import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.

class CustomUser(AbstractUser):
    user_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nama_lengkap = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    ktp = models.ImageField(upload_to='ktp/', null=True)
    nik = models.CharField(max_length=16, unique=True)
    address = models.TextField()
    provinsi = models.CharField(max_length=100)
    kota_asal = models.CharField(max_length=100)
    is_approved = models.BooleanField(default=False)

    USERNAME_FIELD = 'nama_lengkap'
    REQUIRED_FIELDS = ['nama_lengkap', 'email', 'ktp', 'nik', 'address', 'provinsi', 'kota_asal']

    def __str__(self):
        return f"{self.username} - {self.nama_lengkap}"