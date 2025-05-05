from django.db import models
from authentication.models import CustomUser
import uuid

# Create your models here
class Vote(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='votes_given') 
    candidate = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, related_name='votes_received') 
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} voted for {self.candidate}"
