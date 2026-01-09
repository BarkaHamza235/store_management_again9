from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count, Avg
from .models import (
    Customer, ShopCustomer, Cart, CartItem, OnlineOrder, OnlineOrderItem,
    ShippingAddress, ProductReview, Wishlist
)


# ==================== CUSTOMER ====================


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Gestion des profils clients"""
    
    list_display = [
        'get_full_name', 'phone', 'city', 'total_orders_display',
        'total_spent_display', 'loyalty_points', 'created_at'
    ]
    list_filter = [
        'created_at', 'gender', 'country', 'newsletter_subscribed',
        'notifications_enabled'
    ]
    search_fields = [
        'user__username', 'user__email', 'user__first_name',
        'user__last_name', 'phone', 'city'
    ]
    readonly_fields = [
        'created_at', 'updated_at', 'total_orders',
        'total_spent', 'loyalty_points'
    ]
    
    fieldsets = (
        ('Utilisateur Associé', {
            'fields': ('user',)
        }),
        ('Informations Personnelles', {
            'fields': (
                'phone', 'date_of_birth', 'gender',
                'bio', 'profile_picture'
            )
        }),
        ('Adresse Principale', {
            'fields': ('address', 'city', 'postal_code', 'country')
        }),
        ('Statistiques', {
            'fields': ('total_orders', 'total_spent', 'loyalty_points'),
            'classes': ('collapse',)
        }),
        ('Préférences', {
            'fields': ('newsletter_subscribed', 'notifications_enabled')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = 'Nom Complet'
    
    def total_orders_display(self, obj):
        return f"{obj.total_orders} commande{'s' if obj.total_orders > 1 else ''}"
    total_orders_display.short_description = 'Commandes'
    
    def total_spent_display(self, obj):
        return f"{obj.total_spent:,.0f} FCFA"
    total_spent_display.short_description = 'Total Dépensé'


# ==================== SHOP CUSTOMER ====================


@admin.register(ShopCustomer)
class ShopCustomerAdmin(admin.ModelAdmin):
    """Gestion des clients du shop (sans User Django)"""
    
    list_display = [
        'get_full_name', 'email', 'phone', 'is_active',
        'email_verified_badge', 'created_at'
    ]
    list_filter = ['is_active', 'email_verified', 'created_at']
    search_fields = ['email', 'first_name', 'last_name', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'last_login', 'password_hash']
    
    fieldsets = (
        ('Authentification', {
            'fields': ('email', 'password_hash', 'is_active')
        }),
        ('Informations Personnelles', {
            'fields': ('first_name', 'last_name', 'phone')
        }),
        ('Lien Django', {
            'fields': ('user',),
            'classes': ('collapse',)
        }),
        ('Panier & Favoris', {
            'fields': ('cart_items', 'saved_items'),
            'classes': ('collapse',)
        }),
        ('Adresses', {
            'fields': ('addresses', 'default_address'),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': ('email_verified',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'last_login'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Nom Complet'
    
    def email_verified_badge(self, obj):
        if obj.email_verified:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Vérifié</span>'
            )
        return format_html(
            '<span style="color: red; font-weight: bold;">✗ Non vérifié</span>'
        )
    email_verified_badge.short_description = 'Email Vérifié'


# ==================== CART ====================


class CartItemInline(admin.TabularInline):
    """Édition inline des items du panier"""
    
    model = CartItem
    extra = 0
    readonly_fields = ['added_at', 'get_total']
    fields = ['product', 'quantity', 'price', 'get_total', 'added_at']
    can_delete = True
    
    def get_total(self, obj):
        return f"{obj.get_total():,.0f} FCFA"
    get_total.short_description = 'Total'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Gestion des paniers"""
    
    list_display = [
        'id', 'get_user', 'status_badge', 'get_items_count',
        'total_display', 'updated_at'
    ]
    list_filter = ['status', 'created_at', 'updated_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'subtotal', 'tax', 'total']
    inlines = [CartItemInline]
    
    fieldsets = (
        ('Informations', {
            'fields': ('id', 'user', 'status')
        }),
        ('Totaux', {
            'fields': (
                'subtotal', 'tax', 'shipping_cost',
                'discount_amount', 'total'
            ),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_user(self, obj):
        return obj.user.get_full_name() or obj.user.email
    get_user.short_description = 'Utilisateur'
    
    def status_badge(self, obj):
        colors = {
            'active': '#28a745',
            'abandoned': '#ffc107',
            'converted': '#17a2b8',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Statut'
    
    def get_items_count(self, obj):
        return obj.get_items_count()
    get_items_count.short_description = 'Items'
    
    def total_display(self, obj):
        return f"{obj.total:,.0f} FCFA"
    total_display.short_description = 'Total'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """Gestion des items du panier"""
    
    list_display = [
        'product', 'get_cart_user', 'quantity',
        'price_display', 'total_display', 'added_at'
    ]
    list_filter = ['added_at', 'cart__user']
    search_fields = ['product__name', 'cart__user__username']
    readonly_fields = ['added_at']
    
    fieldsets = (
        ('Panier & Produit', {
            'fields': ('cart', 'product')
        }),
        ('Détails', {
            'fields': ('quantity', 'price')
        }),
        ('Date', {
            'fields': ('added_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_cart_user(self, obj):
        return obj.cart.user.email
    get_cart_user.short_description = 'Utilisateur'
    
    def price_display(self, obj):
        return f"{obj.price:,.0f} FCFA"
    price_display.short_description = 'Prix'
    
    def total_display(self, obj):
        return f"{obj.get_total():,.0f} FCFA"
    total_display.short_description = 'Total'


# ==================== ORDERS ====================


class OnlineOrderItemInline(admin.TabularInline):
    """Édition inline des items de commande"""
    
    model = OnlineOrderItem
    extra = 0
    readonly_fields = ['unit_price', 'quantity', 'line_total']
    fields = ['product', 'unit_price', 'quantity', 'line_total']
    can_delete = False


@admin.register(OnlineOrder)
class OnlineOrderAdmin(admin.ModelAdmin):
    """Gestion des commandes en ligne"""
    
    list_display = [
        'order_number', 'customer_link', 'status_badge',
        'total_display', 'payment_method_display',
        'is_paid_badge', 'created_at'
    ]
    list_filter = ['status', 'payment_method', 'is_paid', 'created_at']
    search_fields = [
        'order_number', 'customer__user__username',
        'customer__user__email', 'user__email'
    ]
    readonly_fields = [
        'order_number', 'uuid', 'created_at', 'updated_at',
        'total_amount', 'tax_amount', 'shipping_amount', 'discount_amount'
    ]
    
    fieldsets = (
        ('Numéro de Commande', {
            'fields': ('order_number', 'uuid')
        }),
        ('Client', {
            'fields': ('customer', 'user')
        }),
        ('Adresse de Livraison', {
            'fields': (
                'shipping_address', 'shipping_address_text',
                'shipping_city', 'shipping_postal', 'shipping_country'
            )
        }),
        ('Statut & Paiement', {
            'fields': ('status', 'payment_method', 'is_paid')
        }),
        ('Totaux', {
            'fields': (
                'total_amount', 'tax_amount',
                'shipping_amount', 'discount_amount'
            ),
            'classes': ('collapse',)
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': (
                'created_at', 'updated_at',
                'shipped_at', 'delivered_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [OnlineOrderItemInline]
    
    actions = ['mark_as_confirmed', 'mark_as_shipped', 'mark_as_delivered']
    
    def customer_link(self, obj):
        return f"{obj.customer.user.get_full_name() or obj.customer.user.username}"
    customer_link.short_description = 'Client'
    
    def status_badge(self, obj):
        colors = {
            'PENDING': '#FFA500',
            'CONFIRMED': '#4169E1',
            'PROCESSING': '#9370DB',
            'SHIPPED': '#20B2AA',
            'DELIVERED': '#228B22',
            'CANCELLED': '#DC143C',
            'REFUNDED': '#FF6347',
        }
        color = colors.get(obj.status, '#808080')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Statut'
    
    def payment_method_display(self, obj):
        return obj.get_payment_method_display()
    payment_method_display.short_description = 'Paiement'
    
    def is_paid_badge(self, obj):
        if obj.is_paid:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Payée</span>'
            )
        return format_html(
            '<span style="color: red; font-weight: bold;">✗ Non payée</span>'
        )
    is_paid_badge.short_description = 'Paiement'
    
    def total_display(self, obj):
        return f"{obj.total_amount:,.0f} FCFA"
    total_display.short_description = 'Total'
    
    def mark_as_confirmed(self, request, queryset):
        updated = queryset.filter(
            status__in=['PENDING', 'PROCESSING']
        ).update(status='CONFIRMED')
        self.message_user(request, f'{updated} commande(s) confirmée(s)')
    mark_as_confirmed.short_description = 'Marquer comme Confirmée'
    
    def mark_as_shipped(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(
            status__in=['CONFIRMED', 'PROCESSING']
        ).update(status='SHIPPED', shipped_at=timezone.now())
        self.message_user(request, f'{updated} commande(s) expédiée(s)')
    mark_as_shipped.short_description = 'Marquer comme Expédiée'
    
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='SHIPPED').update(
            status='DELIVERED',
            delivered_at=timezone.now()
        )
        self.message_user(request, f'{updated} commande(s) livrée(s)')
    mark_as_delivered.short_description = 'Marquer comme Livrée'


@admin.register(OnlineOrderItem)
class OnlineOrderItemAdmin(admin.ModelAdmin):
    """Gestion des items de commande"""
    
    list_display = [
        'product', 'order', 'quantity',
        'unit_price_display', 'line_total_display'
    ]
    list_filter = ['order__created_at', 'order__status']
    search_fields = ['product__name', 'order__order_number']
    readonly_fields = ['unit_price', 'quantity', 'line_total']
    
    fieldsets = (
        ('Commande', {
            'fields': ('order',)
        }),
        ('Produit', {
            'fields': ('product',)
        }),
        ('Détails', {
            'fields': ('quantity', 'unit_price', 'line_total')
        }),
    )
    
    def unit_price_display(self, obj):
        return f"{obj.unit_price:,.0f} FCFA"
    unit_price_display.short_description = 'Prix Unitaire'
    
    def line_total_display(self, obj):
        return f"{obj.line_total:,.0f} FCFA"
    line_total_display.short_description = 'Total Ligne'


# ==================== SHIPPING ADDRESS ====================


@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    """Gestion des adresses de livraison"""
    
    list_display = [
        'full_name', 'get_user', 'address_type_display',
        'city', 'country', 'is_default_badge', 'created_at'
    ]
    list_filter = [
        'address_type', 'country', 'is_default', 'created_at'
    ]
    search_fields = [
        'full_name', 'user__username', 'user__email',
        'city', 'street_address'
    ]
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations', {
            'fields': ('address_type', 'is_default')
        }),
        ('Coordonnées', {
            'fields': ('full_name', 'phone_number')
        }),
        ('Adresse', {
            'fields': (
                'street_address', 'apartment_address',
                'city', 'postal_code', 'country'
            )
        }),
        ('Date', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_user(self, obj):
        return obj.user.get_full_name() or obj.user.email
    get_user.short_description = 'Utilisateur'
    
    def address_type_display(self, obj):
        return obj.get_address_type_display()
    address_type_display.short_description = 'Type'
    
    def is_default_badge(self, obj):
        if obj.is_default:
            return format_html(
                '<span style="color: green; font-weight: bold;">★ Par défaut</span>'
            )
        return '◯'
    is_default_badge.short_description = 'Défaut'


# ==================== PRODUCT REVIEW ====================


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    """Gestion des avis produits"""
    
    list_display = [
        'product', 'customer_link', 'rating_stars',
        'is_verified_badge', 'helpful_count', 'created_at'
    ]
    list_filter = ['rating', 'is_verified', 'created_at']
    search_fields = [
        'product__name', 'customer__user__username', 'comment'
    ]
    readonly_fields = ['created_at', 'updated_at', 'helpful_count']
    
    fieldsets = (
        ('Produit & Client', {
            'fields': ('product', 'customer')
        }),
        ('Avis', {
            'fields': ('rating', 'comment')
        }),
        ('Détails', {
            'fields': ('is_verified', 'helpful_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def customer_link(self, obj):
        return obj.customer.user.get_full_name() or obj.customer.user.username
    customer_link.short_description = 'Client'
    
    def rating_stars(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        color = '#28a745' if obj.rating >= 4 else '#ffc107' if obj.rating >= 3 else '#dc3545'
        return format_html(
            '<span style="color: {}; font-weight: bold; font-size: 14px;">{}</span>',
            color,
            stars
        )
    rating_stars.short_description = 'Note'
    
    def is_verified_badge(self, obj):
        if obj.is_verified:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Vérifié</span>'
            )
        return format_html(
            '<span style="color: gray;">Non vérifié</span>'
        )
    is_verified_badge.short_description = 'Achat Vérifié'


# ==================== WISHLIST ====================


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    """Gestion des listes de favoris"""
    
    list_display = ['get_user', 'get_count', 'created_at', 'updated_at']
    search_fields = ['user__username', 'user__email']
    filter_horizontal = ['products']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Produits Favoris', {
            'fields': ('products',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_user(self, obj):
        return obj.user.get_full_name() or obj.user.email
    get_user.short_description = 'Utilisateur'
    
    def get_count(self, obj):
        return f"{obj.get_count()} produit{'s' if obj.get_count() > 1 else ''}"
    get_count.short_description = 'Nombre de Favoris'


# ==================== CUSTOMIZE ADMIN SITE ====================


admin.site.site_header = "Store Manager - Administration"
admin.site.site_title = "Store Manager Admin"
admin.site.index_title = "Bienvenue dans l'administration Store Manager"