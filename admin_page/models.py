from django.contrib.auth.models import AbstractUser, BaseUserManager, Group, Permission
from django.db import models

# Custom User Manager
class UserManager(BaseUserManager):
    def create_user(self, username, email, password=None, role='voter'):
        if not email:
            raise ValueError("Users must have an email address")
        user = self.model(username=username, email=self.normalize_email(email), role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None):
        user = self.create_user(username, email, password, role='admin')
        user.is_admin = True
        user.save(using=self._db)
        return user

# User Model
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('kandidat', 'Kandidat'),
        ('voter', 'Voter')
    )
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='voter')

    # Informasi KTP
    nama_lengkap = models.CharField(max_length=255, default='')
    nik = models.CharField(max_length=16, unique=True, default='0000000000000000')
    address = models.TextField(blank=True, default='')
    provinsi = models.CharField(max_length=100, default='Unknown')
    kota_asal = models.CharField(max_length=100, default='Unknown')

    objects = UserManager()
    
    groups = models.ManyToManyField(Group, related_name="custom_user_groups", blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name="custom_user_permissions", blank=True)

    def __str__(self):
        return self.username

# Model Event Pemilu
class EventPemilu(models.Model):
    election_id = models.AutoField(primary_key=True)
    nama_pemilu = models.CharField(max_length=255, default='Pemilu Default')
    tanggal_mulai = models.DateField(auto_now_add=True)
    tanggal_selesai = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.nama_pemilu

# Model Kandidat
class Kandidat(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, limit_choices_to={'role': 'kandidat'})
    election = models.ForeignKey(EventPemilu, on_delete=models.CASCADE, default=1)
    
    def __str__(self):
        return f"{self.user.nama_lengkap} - {self.election.nama_pemilu}"

# Model Kampanye
class Kampanye(models.Model):
    kandidat = models.ForeignKey(Kandidat, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')], default='pending')

    def __str__(self):
        return f"Kampanye oleh {self.kandidat.user.nama_lengkap} ({self.status})"

# Model Datum Voting
class DatumVoting(models.Model):
    voter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="voter_votes", limit_choices_to={'role': 'voter'})
    kandidat = models.ForeignKey(Kandidat, on_delete=models.CASCADE)
    election = models.ForeignKey(EventPemilu, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.voter.nama_lengkap} voted for {self.kandidat.user.nama_lengkap} in {self.election.nama_pemilu}"

# Model Voters
class Voters(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, limit_choices_to={'role': 'voter'})
    has_voted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.nama_lengkap} - {'Voted' if self.has_voted else 'Not Voted'}"

# Model Admin
class Admin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, limit_choices_to={'role': 'admin'})

    def __str__(self):
        return self.user.nama_lengkap