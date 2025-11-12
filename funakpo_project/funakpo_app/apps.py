from django.apps import AppConfig


class FunakpoAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'funakpo_app'

    def ready(self):
        import funakpo_app.signals
