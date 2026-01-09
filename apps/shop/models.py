from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from apps.core.models import Product
from decimal import Decimal
import uuid
import hashlib
import secrets


User = get_user_model()



# ==================== CUSTOMER PROFILE ====================



class Customer(models.Model):
    """Profil client enrichi pour la boutique en ligne"""
    
    GENDER_CHOICES = [
        ('M', 'Homme'),
        ('F', 'Femme'),
        ('O', 'Autre'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    date_of_birth = models.DateField(blank=True, null=True, verbose_name="Date de naissance")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, verbose_name="Genre")
    bio = models.TextField(blank=True, null=True, verbose_name="Biographie")
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True, verbose_name="Photo de profil")
    
    # Adresse principale
    address = models.TextField(blank=True, verbose_name="Adresse")
    city = models.CharField(max_length=100, blank=True, verbose_name="Ville")
    postal_code = models.CharField(max_length=20, blank=True, verbose_name="Code postal")
    country = models.CharField(max_length=100, default='Sénégal', verbose_name="Pays")
    
    # Statistiques
    total_orders = models.PositiveIntegerField(default=0, verbose_name="Total commandes")
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Total dépensé")
    loyalty_points = models.PositiveIntegerField(default=0, verbose_name="Points de fidélité")
    
    # Préférences
    newsletter_subscribed = models.BooleanField(default=True, verbose_name="Abonné à la newsletter")
    notifications_enabled = models.BooleanField(default=True, verbose_name="Notifications activées")
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Mis à jour le")
    
    class Meta:
        verbose_name = "Profil Client"
        verbose_name_plural = "Profils Clients"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Profil - {self.user.get_full_name() or self.user.username}"
    
    def get_full_name(self):
        """Retourne le nom complet du client"""
        return self.user.get_full_name() or self.user.username


# ==================== SHOP CUSTOMER - AUTHENTIFICATION LÉGÈRE ====================


class ShopCustomer(models.Model):
    """
    Modèle OPTIONNEL pour clients du shop sans User Django
    Permet authentification légère et séparée
    Compatible avec Customer existant
    """
    
    # Identifiants
    email = models.EmailField(unique=True, max_length=255, db_index=True)
    password_hash = models.CharField(max_length=255)
    
    # Infos personnelles
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    
    # Lien optionnel avec User Django
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='shop_customer',
        verbose_name="Utilisateur Django (optionnel)"
    )
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    # Statut
    is_active = models.BooleanField(default=True)
    email_verified = models.BooleanField(default=False)
    
    # Données panier et favoris
    cart_items = models.JSONField(default=list, blank=True)
    saved_items = models.JSONField(default=list, blank=True)
    
    # Adresses
    addresses = models.JSONField(default=list, blank=True)
    default_address = models.IntegerField(null=True, blank=True)
    
    class Meta:
        db_table = 'shop_shop_customer'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    def set_password(self, raw_password):
        """Hash sécurisé du mot de passe avec salt (SHA256 + salt aléatoire)"""
        salt = secrets.token_hex(32)
        password_hash = hashlib.sha256((raw_password + salt).encode()).hexdigest()
        self.password_hash = f"{salt}:{password_hash}"
    
    def verify_password(self, raw_password):
        """Vérifie le mot de passe contre le hash stocké"""
        if ':' not in self.password_hash:
            return self.password_hash == hashlib.sha256(raw_password.encode()).hexdigest()
        
        salt, password_hash = self.password_hash.split(':')
        new_hash = hashlib.sha256((raw_password + salt).encode()).hexdigest()
        return password_hash == new_hash
    
    def get_full_name(self):
        """Retourne le nom complet"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def update_last_login(self):
        """Met à jour la dernière connexion"""
        from django.utils import timezone
        self.last_login = timezone.now()
        self.save(update_fields=['last_login'])
    
    def add_to_cart(self, product_id, quantity=1):
        """Ajoute un produit au panier"""
        if not self.cart_items:
            self.cart_items = []
        
        for item in self.cart_items:
            if item['product_id'] == product_id:
                item['quantity'] += quantity
                self.save()
                return
        
        from django.utils import timezone
        self.cart_items.append({
            'product_id': product_id,
            'quantity': quantity,
            'added_at': timezone.now().isoformat()
        })
        self.save()
    
    def remove_from_cart(self, product_id):
        """Retire un produit du panier"""
        self.cart_items = [item for item in self.cart_items if item['product_id'] != product_id]
        self.save()
    
    def clear_cart(self):
        """Vide le panier"""
        self.cart_items = []
        self.save()
    
    def get_cart_count(self):
        """Retourne le nombre d'articles dans le panier"""
        return sum(item.get('quantity', 0) for item in self.cart_items)


# ==================== PANIER ====================



class Cart(models.Model):
    """Panier client persistant"""
    
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('abandoned', 'Abandonné'),
        ('converted', 'Converti en commande'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart', verbose_name="Utilisateur")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Statut")
    
    # Totaux
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Sous-total")
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Taxe")
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Frais de port")
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Réduction")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Total")
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Mis à jour le")
    
    class Meta:
        verbose_name = "Panier"
        verbose_name_plural = "Paniers"
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Panier de {self.user.username} - {self.total} FCFA"
    
    def get_items_count(self):
        """Retourne le nombre d'items dans le panier"""
        return self.items.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
    
    def calculate_total(self):
        """Recalcule le total du panier"""
        self.subtotal = sum(item.get_total() for item in self.items.all())
        self.tax = self.subtotal * Decimal('0.05')  # 5% de taxe
        self.total = self.subtotal + self.tax + self.shipping_cost - self.discount_amount
        self.save()
        return self.total
    
    def clear_cart(self):
        """Vide le panier"""
        self.items.all().delete()
        self.calculate_total()
    
    def is_empty(self):
        """Vérifie si le panier est vide"""
        return self.items.count() == 0




class CartItem(models.Model):
    """Item dans le panier"""
    
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name="Panier")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Produit")
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name="Quantité"
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Ajouté le")
    
    class Meta:
        verbose_name = "Item Panier"
        verbose_name_plural = "Items Panier"
        unique_together = ('cart', 'product')
    
    def __str__(self):
        return f"{self.product.name} x{self.quantity} dans le panier de {self.cart.user.username}"
    
    def get_total(self):
        """Retourne le total pour cet item"""
        return self.price * self.quantity
    
    def clean(self):
        """Valide les données"""
        if self.quantity > 999:
            raise ValidationError("Quantité maximale dépassée (999)")
        if self.quantity < 1:
            raise ValidationError("La quantité doit être au minimum 1")
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
        self.cart.calculate_total()




# ==================== ADRESSE DE LIVRAISON ====================



class ShippingAddress(models.Model):
    """Adresse de livraison client"""
    
    ADDRESS_TYPE_CHOICES = [
        ('home', 'Domicile'),
        ('work', 'Travail'),
        ('other', 'Autre'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shipping_addresses', verbose_name="Utilisateur")
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPE_CHOICES, default='home', verbose_name="Type d'adresse")
    full_name = models.CharField(max_length=100, verbose_name="Nom complet")
    phone_number = models.CharField(max_length=20, verbose_name="Numéro de téléphone")
    street_address = models.CharField(max_length=255, verbose_name="Adresse")
    apartment_address = models.CharField(max_length=255, blank=True, null=True, verbose_name="Appartement/Bureau")
    city = models.CharField(max_length=100, verbose_name="Ville")
    postal_code = models.CharField(max_length=20, verbose_name="Code postal")
    country = models.CharField(max_length=100, verbose_name="Pays")
    
    is_default = models.BooleanField(default=False, verbose_name="Adresse par défaut")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créée le")
    
    class Meta:
        verbose_name = "Adresse de Livraison"
        verbose_name_plural = "Adresses de Livraison"
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.city}"
    
    def get_full_address(self):
        """Retourne l'adresse complète formatée"""
        address = f"{self.street_address}"
        if self.apartment_address:
            address += f", {self.apartment_address}"
        address += f", {self.postal_code} {self.city}, {self.country}"
        return address




# ==================== COMMANDES ====================



class OnlineOrder(models.Model):
    """Commandes en ligne améliorées"""
    
    STATUS_CHOICES = [
        ('PENDING', 'En attente de paiement'),
        ('CONFIRMED', 'Confirmée'),
        ('PROCESSING', 'En traitement'),
        ('SHIPPED', 'Expédiée'),
        ('DELIVERED', 'Livrée'),
        ('CANCELLED', 'Annulée'),
        ('REFUNDED', 'Remboursée'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('CARD', 'Carte bancaire'),
        ('COD', 'Paiement à la livraison'),
        ('PAYPAL', 'PayPal'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('BANK_TRANSFER', 'Virement bancaire'),
    ]
    
    # Identifiant unique
    order_number = models.CharField(max_length=50, unique=True, verbose_name="Numéro de commande")
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, verbose_name="UUID")
    
    # Utilisateur (Customer ou directement User)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders', verbose_name="Client")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='online_orders', null=True, blank=True, verbose_name="Utilisateur")
    
    # Adresse de livraison
    shipping_address = models.ForeignKey(
        ShippingAddress,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Adresse de livraison"
    )
    
    # Adresses stockées pour historique
    shipping_address_text = models.TextField(blank=True, default='', verbose_name="Adresse de livraison (texte)")
    shipping_city = models.CharField(max_length=100, blank=True, default='', verbose_name="Ville")
    shipping_postal = models.CharField(max_length=20, blank=True, default='', verbose_name="Code postal")
    shipping_country = models.CharField(max_length=100, blank=True, default='', verbose_name="Pays")
    
    # Statut
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="Statut")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="Méthode de paiement")
    is_paid = models.BooleanField(default=False, verbose_name="Payée")
    
    # Totaux
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Montant total")
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Taxe")
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Frais de port")
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Réduction")
    
    # Notes
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créée le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Mise à jour")
    shipped_at = models.DateTimeField(blank=True, null=True, verbose_name="Expédiée le")
    delivered_at = models.DateTimeField(blank=True, null=True, verbose_name="Livrée le")
    
    class Meta:
        verbose_name = "Commande En Ligne"
        verbose_name_plural = "Commandes En Ligne"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', '-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['order_number']),
        ]
    
    def __str__(self):
        return f"Commande {self.order_number} - {self.customer.user.username}"
    
    def get_items_count(self):
        """Retourne le nombre d'items dans la commande"""
        return self.items.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
    
    def can_be_cancelled(self):
        """Vérifie si la commande peut être annulée"""
        return self.status in ['PENDING', 'CONFIRMED']
    
    def can_be_refunded(self):
        """Vérifie si la commande peut être remboursée"""
        return self.status == 'DELIVERED' and self.is_paid




# ==================== ITEMS DE COMMANDE ====================



class OnlineOrderItem(models.Model):
    """Articles de la commande"""
    
    order = models.ForeignKey(OnlineOrder, on_delete=models.CASCADE, related_name='items', verbose_name="Commande")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="Produit")
    quantity = models.IntegerField(validators=[MinValueValidator(1)], verbose_name="Quantité")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire")
    line_total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Total ligne")
    
    class Meta:
        verbose_name = "Article Commande"
        verbose_name_plural = "Articles Commande"
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_total(self):
        """Retourne le total pour cet item"""
        return self.unit_price * self.quantity




# ==================== AVIS CLIENTS ====================



class ProductReview(models.Model):
    """Avis clients sur les produits"""
    
    RATING_CHOICES = [(i, f"{i} étoile{'s' if i > 1 else ''}") for i in range(1, 6)]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name="Produit")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='reviews', verbose_name="Client")
    rating = models.IntegerField(choices=RATING_CHOICES, default=5, verbose_name="Note")
    comment = models.TextField(blank=True, verbose_name="Commentaire")
    is_verified = models.BooleanField(default=False, verbose_name="Achat vérifié")
    helpful_count = models.PositiveIntegerField(default=0, verbose_name="Trouvé utile")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Mis à jour le")
    
    class Meta:
        verbose_name = "Avis Produit"
        verbose_name_plural = "Avis Produits"
        unique_together = ('product', 'customer')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - {self.rating}/5 par {self.customer.user.username}"




# ==================== FAVORIS / WISHLIST ====================



class Wishlist(models.Model):
    """Liste de favoris de l'utilisateur"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wishlist', verbose_name="Utilisateur")
    products = models.ManyToManyField(Product, related_name='wishlist_users', verbose_name="Produits")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créée le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Mise à jour")
    
    class Meta:
        verbose_name = "Liste de Favoris"
        verbose_name_plural = "Listes de Favoris"
    
    def __str__(self):
        return f"Favoris de {self.user.username}"
    
    def add_product(self, product):
        """Ajoute un produit aux favoris"""
        self.products.add(product)
    
    def remove_product(self, product):
        """Retire un produit des favoris"""
        self.products.remove(product)
    
    def is_in_wishlist(self, product):
        """Vérifie si un produit est dans les favoris"""
        return self.products.filter(id=product.id).exists()
    
    def get_count(self):
        """Retourne le nombre de produits dans les favoris"""
        return self.products.count()




# ==================== SIGNAUX ====================



from django.db.models.signals import post_save
from django.dispatch import receiver



@receiver(post_save, sender=User)
def create_customer_profile(sender, instance, created, **kwargs):
    """Crée un profil client automatiquement à la création d'un utilisateur"""
    if created:
        Customer.objects.get_or_create(user=instance)
        Cart.objects.get_or_create(user=instance)
        Wishlist.objects.get_or_create(user=instance)



@receiver(post_save, sender=User)
def save_customer_profile(sender, instance, **kwargs):
    """Sauvegarde le profil client"""
    if hasattr(instance, 'customer_profile'):
        instance.customer_profile.save()