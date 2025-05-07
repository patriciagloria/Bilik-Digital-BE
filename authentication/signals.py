from django.db.models.signals import post_migrate
from django.dispatch import receiver
from authentication.models import Role

@receiver(post_migrate)
def create_default_roles(sender, **kwargs):
    # Batasi agar hanya trigger saat migrate untuk app ini
    if sender.name == "authentication":
        default_roles = ['admin', 'kandidat', 'voter']
        for role_name in default_roles:
            Role.objects.get_or_create(role_name=role_name)