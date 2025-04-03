from django.db import models
from authentication.models import CustomUser

class Campaign(models.Model):
    kandidat = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    visi = models.TextField()
    misi = models.TextField()
    materi = models.FileField(upload_to='materi_kampanye/')
    is_verified = models.BooleanField(default=False)  # diverifikasi admin
    is_deleted = models.BooleanField(default=False)  # soft delete
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
