from django.db import models
from authentication.models import CustomUser

# Create your models here.
class Candidate(models.Model):
    name = models.CharField(max_length=100)
    party = models.IntegerField(default=0)

    def __str__(self):
        return self.name
    
class Vote(models.Model):
    # user hanya boleh memilih sekali
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} voted for {self.candidate.name}"
