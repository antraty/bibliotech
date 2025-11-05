from django.apps import AppConfig


class BiblioConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'biblio'

from django.apps import AppConfig

class BiblioConfig(AppConfig):
    name = 'biblio'

    def ready(self):
        import biblio.signals
