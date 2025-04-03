from authentication.models import CustomUser
from django.db import models
from kampanye.models import Campaign


class AdminPage(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='admin_profile')

    def __str__(self):
        return f"Admin: {self.user.nama_lengkap}"
    
    def review_campaign(self, campaign, is_approved, notes=""):
        """Admin mereview kampanye."""
        campaign.is_verified = is_approved
        campaign.save()

        # Bisa simpan log review jika perlu
        CampaignReview.objects.create(
            campaign=campaign,
            reviewed_by=self,
            review_notes=notes,
            is_approved=is_approved
        )

class CampaignReview(models.Model):
    campaign = models.OneToOneField(Campaign, on_delete=models.CASCADE, related_name="review")
    reviewed_by = models.ForeignKey(AdminPage, on_delete=models.CASCADE, related_name="reviewed_campaigns")
    review_notes = models.TextField(blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    reviewed_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Review by {self.reviewed_by.user.username} - Approved: {self.is_approved}"
