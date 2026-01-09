from django.apps import AppConfig


class ShopConfig(AppConfig):
    """Configuration de l'application shop - Boutique en ligne"""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.shop'
    verbose_name = 'Boutique en Ligne'