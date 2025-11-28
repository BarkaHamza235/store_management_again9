# apps/shop/models.py

from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import Product
from decimal import Decimal

User = get_user_model()


class Customer(models.Model):
    """Profil client pour la boutique en ligne"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='France')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profil - {self.user.get_full_name()}"


class ProductReview(models.Model):
    """Avis clients sur les produits"""
    RATING_CHOICES = [(i, f"{i} etoile{'s' if i > 1 else ''}") for i in range(1, 6)]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=RATING_CHOICES, default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('product', 'customer')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - {self.rating}/5"


class OnlineOrder(models.Model):
    """Commandes en ligne"""
    STATUS_CHOICES = [
        ('PENDING', 'En attente de paiement'),
        ('PAID', 'Payee'),
        ('PROCESSING', 'En traitement'),
        ('SHIPPED', 'Expediee'),
        ('DELIVERED', 'Livree'),
        ('CANCELLED', 'Annulee'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('CARD', 'Carte bancaire'),
        ('COD', 'Paiement a la livraison'),
        ('PAYPAL', 'PayPal'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=50, unique=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100)
    shipping_postal = models.CharField(max_length=20)
    shipping_country = models.CharField(max_length=100)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Commande {self.order_number}"


class OnlineOrderItem(models.Model):
    """Articles de la commande"""
    order = models.ForeignKey(OnlineOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
