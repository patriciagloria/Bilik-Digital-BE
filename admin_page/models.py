from django.db import models
from authentication.models import CustomUser
from django.db import models
from authentication.models import CustomUser

class Election(models.Model):
    name = models.CharField(max_length=255)
    date = models.DateField()
    STATUS_CHOICES = [
        ('Upcoming', 'Upcoming'),
        ('Scheduled', 'Scheduled'),
        ('Ongoing', 'Ongoing'),
        ('Completed', 'Completed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Candidate(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    party = models.CharField(max_length=255)
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Verified', 'Verified'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    
    def __str__(self):
        return f"{self.user.nama_lengkap} - {self.party}"

class Voter(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Verified', 'Verified'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    verification_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.nama_lengkap} - {self.status}"

class Vote(models.Model):
    voter = models.ForeignKey(Voter, on_delete=models.CASCADE)
    election = models.ForeignKey(Election, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        # Ensure each voter can only vote once per election
        unique_together = ('voter', 'election')
    
    def __str__(self):
        return f"Vote by {self.voter.user.nama_lengkap} in {self.election.name}"

class Campaign(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    content = models.TextField()
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Campaign by {self.candidate.user.nama_lengkap}"
