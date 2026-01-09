from django.apps import AppConfig


class ShopConfig(AppConfig):
    """Configuration de l'application shop - Boutique en ligne"""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.shop'
    verbose_name = 'Boutique en Ligne'
    
    def ready(self):
        """
        Initialisation de l'application.
        Importe les signaux Django lors du chargement de l'app.
        """
        import apps.shop.signals  # noqa