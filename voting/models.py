from django.db import models
from authentication.models import CustomUser
    
class Vote(models.Model):
    # user hanya boleh memilih sekali
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='user_vote')
    candidate = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='votes')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} voted for {self.candidate.name}"
