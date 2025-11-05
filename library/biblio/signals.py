from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Livre, ReadingClub

@receiver(post_save, sender=Livre)
def create_reading_club_for_livre(sender, instance, created, **kwargs):
    if created:
        if not ReadingClub.objects.filter(livre=instance).exists():
            ReadingClub.objects.create(
                nom=f"Club de lecture : {instance.titre}",
                livre=instance,
                description=f"Club de lecture pour le livre {instance.titre}"
            )