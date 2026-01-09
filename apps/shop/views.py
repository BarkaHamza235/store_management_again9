from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, DetailView, ListView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Avg, Count, FloatField, Sum
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from django.utils import timezone
from decimal import Decimal
import json

from apps.core.models import Product, Category
from .models import (
    Cart, CartItem, OnlineOrder, OnlineOrderItem, ShippingAddress,
    Customer, ProductReview, Wishlist, ShopCustomer
)
from .forms import (
    ShopAddToCartForm,
    ShopUpdateCartItemForm,
    ShopCartCheckoutForm,
    ShopShippingAddressForm,
    ShopOnlineOrderForm,
    ShopOrderCancellationForm,
    ShopProductReviewForm,
    ShopReviewFilterForm,
    ShopAddToWishlistForm,
    ShopProductSearchForm,
    ShopPaymentForm,
    ShopUserLoginForm,
    ShopUserRegisterForm,
)




# ==================== AUTHENTIFICATION ====================




class ShopUserLoginView(TemplateView):
    """
    Vue pour connecter les clients du Shop
    URL: /login/
    Template: shop/login.html
    """
    template_name = 'shop/login.html'
    
    def get(self, request, *args, **kwargs):
        """GET request: Affiche le formulaire de login"""
        if request.user.is_authenticated:
            return redirect('shop:shop_home')
        
        form = ShopUserLoginForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        """POST request: Traite l'authentification"""
        form = ShopUserLoginForm(request.POST)
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                # ✅ Utilisateur authentifié
                login(request, user)
                messages.success(request, f'Bienvenue {user.first_name or username}!')
                return redirect('shop:shop_home')
            else:
                # ❌ Authentification échouée
                messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
                form.add_error(None, 'Identifiants invalides')
        
        return render(request, self.template_name, {'form': form})




class ShopUserRegisterView(TemplateView):
    """
    Vue pour enregistrer les clients du Shop
    URL: /register/
    Template: shop/register.html
    """
    template_name = 'shop/register.html'
    
    def get(self, request, *args, **kwargs):
        """GET request: Affiche le formulaire d'enregistrement"""
        if request.user.is_authenticated:
            return redirect('shop:shop_home')
        
        form = ShopUserRegisterForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        """POST request: Crée un nouvel utilisateur (client)"""
        form = ShopUserRegisterForm(request.POST)
        
        if form.is_valid():
            # ✅ Formulaire valide, créer l'utilisateur
            user = form.save(commit=False)
            user.is_staff = False  # S'assurer que c'est un CLIENT
            user.is_superuser = False
            user.save()
            
            # Auto-login après enregistrement
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Compte créé avec succès! Bienvenue {user.first_name or username}!')
                return redirect('shop:shop_home')
            else:
                messages.error(request, 'Erreur lors de la création du compte.')
                return redirect('shop:shop_login')
        else:
            # ❌ Formulaire invalide, afficher les erreurs
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, f'{field}: {error}')
        
        return render(request, self.template_name, {'form': form})




def shop_user_logout(request):
    """
    Vue pour déconnecter les clients du Shop
    URL: /logout/
    """
    if request.user.is_authenticated:
        username = request.user.first_name or request.user.username
        logout(request)
        messages.success(request, f'Au revoir {username}! Vous avez été déconnecté.')
    
    return redirect('shop:shop_home')




# ==================== FIN AUTHENTIFICATION ====================




# ==================== SHOP HOME ====================




class ShopHomeView(TemplateView):
    """Page d'accueil de la boutique avec produits et filtres"""
    
    template_name = 'shop/shop_home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        
        # Récupération des filtres
        search_query = self.request.GET.get('q', '').strip()
        category_id = self.request.GET.get('category', '')
        sort_by = self.request.GET.get('sort', 'newest')
        
        # Requête de base - produits actifs avec annotations
        base_products = Product.objects.filter(status=Product.Status.ACTIVE).annotate(
            avg_rating=Coalesce(Avg('reviews__rating'), 0.0, output_field=FloatField()),
            review_count=Count('reviews', distinct=True)
        )
        
        # Filtrer par recherche si applicable
        if search_query:
            base_products = base_products.filter(
                Q(name__icontains=search_query) | 
                Q(description__icontains=search_query) |
                Q(category__name__icontains=search_query)
            )
        
        # Filtrer par catégorie si applicable
        if category_id:
            try:
                category_id_int = int(category_id)
                base_products = base_products.filter(category_id=category_id_int)
            except (ValueError, TypeError):
                pass
        
        # Trier les produits
        if sort_by == 'price_low':
            base_products = base_products.order_by('price')
        elif sort_by == 'price_high':
            base_products = base_products.order_by('-price')
        elif sort_by == 'popular':
            base_products = base_products.order_by('-review_count', '-created_at')
        elif sort_by == 'rating':
            base_products = base_products.order_by('-avg_rating', '-review_count')
        else:  # newest
            base_products = base_products.order_by('-created_at')
        
        # Grouper par catégorie
        all_categories = Category.objects.all().order_by('name')
        
        # Créer un dictionnaire avec les produits pour chaque catégorie
        categories_with_products = []
        for category in all_categories:
            category_products = base_products.filter(category=category)
            if category_products.exists():
                categories_with_products.append({
                    'category': category,
                    'products': category_products[:8]  # Limiter à 8 produits par catégorie
                })
        
        # Récupérer le panier de l'utilisateur
        cart = None
        cart_count = 0
        if self.request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=self.request.user)
            cart_count = cart.get_items_count()
        
        # Récupérer les favoris
        in_wishlist_ids = []
        if self.request.user.is_authenticated:
            try:
                wishlist = self.request.user.wishlist
                in_wishlist_ids = list(wishlist.products.values_list('id', flat=True))
            except Wishlist.DoesNotExist:
                # Créer automatiquement si n'existe pas
                wishlist = Wishlist.objects.create(user=self.request.user)
                in_wishlist_ids = []
        
        ctx.update({
            'categories_with_products': categories_with_products,
            'all_categories': all_categories,
            'search_query': search_query,
            'selected_category': category_id,
            'sort_by': sort_by,
            'cart_count': cart_count,
            'in_wishlist_ids': in_wishlist_ids,
        })
        
        return ctx




# ==================== PRODUCT DETAIL ====================




class ShopProductDetailView(DetailView):
    """Affiche les détails d'un produit avec avis et produits similaires"""
    
    model = Product
    template_name = 'shop/product_detail.html'
    context_object_name = 'product'
    pk_url_kwarg = 'product_id'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        product = self.get_object()
        
        # Récupérer les avis avec pagination
        reviews = product.reviews.all().order_by('-created_at')
        avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
        
        paginator = Paginator(reviews, 10)
        page_number = self.request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)
        
        # Produits similaires
        similar_products = Product.objects.filter(
            category=product.category,
            status=Product.Status.ACTIVE
        ).exclude(id=product.id)[:4].annotate(
            avg_rating=Coalesce(Avg('reviews__rating'), 0.0, output_field=FloatField()),
            review_count=Count('reviews', distinct=True)
        )
        
        # Vérifier si c'est dans les favoris
        is_in_wishlist = False
        if self.request.user.is_authenticated:
            try:
                is_in_wishlist = self.request.user.wishlist.is_in_wishlist(product)
            except Wishlist.DoesNotExist:
                Wishlist.objects.create(user=self.request.user)
                is_in_wishlist = False
        
        # Récupérer le panier
        cart = None
        if self.request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=self.request.user)
        
        # Vérifier si l'utilisateur peut commenter
        can_review = False
        if self.request.user.is_authenticated:
            # Vérifier si l'utilisateur a acheté ce produit
            has_purchased = OnlineOrderItem.objects.filter(
                product=product,
                order__user=self.request.user,
                order__status__in=['DELIVERED', 'SHIPPED']
            ).exists()
            can_review = has_purchased
        
        ctx.update({
            'page_obj': page_obj,
            'reviews': page_obj.object_list,
            'avg_rating': avg_rating,
            'review_count': reviews.count(),
            'similar_products': similar_products,
            'is_in_wishlist': is_in_wishlist,
            'cart': cart,
            'can_review': can_review,
            'review_form': ProductReviewForm(),
        })
        
        return ctx




# ==================== PANIER ====================




@login_required(login_url='shop:shop_login')
def shop_view_cart(request):
    """Affiche le panier de l'utilisateur"""
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    context = {
        'cart': cart,
        'items': cart.items.all(),
    }
    
    return render(request, 'shop/cart.html', context)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_add_to_cart(request):
    """Ajoute un produit au panier (AJAX)"""
    
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity', 1))
        
        # Validation
        if quantity < 1:
            return JsonResponse({'success': False, 'message': 'Quantité invalide'}, status=400)
        
        # Récupérer le produit
        product = get_object_or_404(Product, id=product_id, status=Product.Status.ACTIVE)
        
        # Vérifier le stock
        if product.stock_quantity < quantity:
            return JsonResponse({
                'success': False,
                'message': f'Stock insuffisant. Disponible: {product.stock_quantity}'
            }, status=400)
        
        # Récupérer ou créer le panier
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Ajouter/Mettre à jour l'item
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'price': product.price, 'quantity': quantity}
        )
        
        if not item_created:
            # Si l'item existe déjà, augmenter la quantité
            new_quantity = cart_item.quantity + quantity
            if new_quantity > product.stock_quantity:
                return JsonResponse({
                    'success': False,
                    'message': f'Quantité maximale (stock) atteinte. Disponible: {product.stock_quantity}'
                }, status=400)
            cart_item.quantity = new_quantity
            cart_item.save()
        
        # Recalculer le total du panier
        cart.calculate_total()
        
        return JsonResponse({
            'success': True,
            'message': f'{product.name} ajouté au panier',
            'cart_count': cart.get_items_count(),
            'cart_total': str(cart.total),
        })
    
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Données JSON invalides'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Erreur: {str(e)}'}, status=500)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_update_cart_item(request, item_id):
    """Met à jour la quantité d'un item du panier"""
    
    try:
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
        
        if quantity < 1:
            cart_item.delete()
            messages.success(request, 'Item supprimé du panier')
        else:
            if quantity > cart_item.product.stock_quantity:
                return JsonResponse({
                    'success': False,
                    'message': f'Stock insuffisant. Disponible: {cart_item.product.stock_quantity}'
                }, status=400)
            
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Quantité mise à jour')
        
        cart_item.cart.calculate_total()
        
        return JsonResponse({
            'success': True,
            'cart_total': str(cart_item.cart.total),
            'cart_count': cart_item.cart.get_items_count(),
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_remove_from_cart(request, item_id):
    """Retire un item du panier"""
    
    try:
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        product_name = cart_item.product.name
        cart = cart_item.cart
        
        cart_item.delete()
        cart.calculate_total()
        
        messages.success(request, f'{product_name} retiré du panier')
        
        return JsonResponse({
            'success': True,
            'cart_count': cart.get_items_count(),
            'cart_total': str(cart.total),
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_clear_cart(request):
    """Vide complètement le panier"""
    
    try:
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart.clear_cart()
        
        messages.success(request, 'Panier vidé')
        
        return JsonResponse({
            'success': True,
            'cart_count': 0,
            'cart_total': '0.00',
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




# ==================== CHECKOUT ====================




@login_required(login_url='shop:shop_login')
def shop_checkout(request):
    """Page de checkout"""
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    if cart.is_empty():
        messages.warning(request, 'Votre panier est vide')
        return redirect('shop:shop_home')
    
    # Récupérer les adresses de l'utilisateur
    shipping_addresses = request.user.shipping_addresses.all()
    default_address = shipping_addresses.filter(is_default=True).first()
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        shipping_address_id = request.POST.get('shipping_address')
        notes = request.POST.get('notes', '')
        
        # Validation
        if not payment_method:
            messages.error(request, 'Sélectionnez une méthode de paiement')
            return render(request, 'shop/checkout.html', {
                'cart': cart,
                'shipping_addresses': shipping_addresses,
                'default_address': default_address,
            })
        
        # Récupérer l'adresse de livraison
        shipping_address = None
        if shipping_address_id:
            shipping_address = get_object_or_404(
                ShippingAddress,
                id=shipping_address_id,
                user=request.user
            )
        
        # Créer la commande
        order = shop_create_order(
            user=request.user,
            cart=cart,
            payment_method=payment_method,
            shipping_address=shipping_address,
            notes=notes
        )
        
        # Vider le panier
        cart.clear_cart()
        cart.status = 'converted'
        cart.save()
        
        # Créer un nouveau panier
        new_cart = Cart.objects.create(user=request.user)
        
        messages.success(request, 'Commande créée avec succès!')
        return redirect('shop:order_confirmation', order_id=order.id)
    
    context = {
        'cart': cart,
        'shipping_addresses': shipping_addresses,
        'default_address': default_address,
    }
    
    return render(request, 'shop/checkout.html', context)




def shop_create_order(user, cart, payment_method, shipping_address=None, notes=''):
    """Crée une commande à partir du panier"""
    
    # Créer le profil client s'il n'existe pas
    try:
        customer = user.customer_profile
    except Customer.DoesNotExist:
        customer = Customer.objects.create(user=user)
    
    # Générer un numéro de commande unique
    last_order = OnlineOrder.objects.order_by('-id').first()
    order_number = f"CMD-{(last_order.id if last_order else 0) + 1:06d}"
    
    # Préparer les données d'adresse
    if shipping_address:
        shipping_address_text = shipping_address.get_full_address()
        shipping_city = shipping_address.city
        shipping_postal = shipping_address.postal_code
        shipping_country = shipping_address.country
    else:
        shipping_address_text = f"{customer.address}, {customer.city}"
        shipping_city = customer.city
        shipping_postal = customer.postal_code
        shipping_country = customer.country
    
    # Créer la commande
    order = OnlineOrder.objects.create(
        order_number=order_number,
        customer=customer,
        user=user,
        shipping_address=shipping_address,
        shipping_address_text=shipping_address_text,
        shipping_city=shipping_city,
        shipping_postal=shipping_postal,
        shipping_country=shipping_country,
        payment_method=payment_method,
        total_amount=cart.total,
        tax_amount=cart.tax,
        shipping_amount=cart.shipping_cost,
        discount_amount=cart.discount_amount,
        notes=notes,
    )
    
    # Créer les items de la commande
    for cart_item in cart.items.all():
        OnlineOrderItem.objects.create(
            order=order,
            product=cart_item.product,
            quantity=cart_item.quantity,
            unit_price=cart_item.price,
            line_total=cart_item.get_total(),
        )
        
        # Réduire le stock
        cart_item.product.stock_quantity -= cart_item.quantity
        cart_item.product.save()
    
    # Mettre à jour les stats du profil
    customer.total_orders += 1
    customer.total_spent += order.total_amount
    customer.loyalty_points += int(order.total_amount / 1000)
    customer.save()
    
    return order




# ==================== COMMANDES ====================




@login_required(login_url='shop:shop_login')
def shop_order_confirmation(request, order_id):
    """Page de confirmation de commande"""
    
    order = get_object_or_404(OnlineOrder, id=order_id, user=request.user)
    
    context = {
        'order': order,
        'items': order.items.all(),
    }
    
    return render(request, 'shop/order_confirmation.html', context)




@login_required(login_url='shop:shop_login')
def shop_user_dashboard(request):
    """Tableau de bord utilisateur"""
    
    try:
        customer = request.user.customer_profile
    except Customer.DoesNotExist:
        customer = Customer.objects.create(user=request.user)
    
    orders = request.user.online_orders.all()[:5]
    
    # Statistiques
    total_orders = request.user.online_orders.count()
    total_spent = request.user.online_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.00')
    pending_orders = request.user.online_orders.filter(status__in=['PENDING', 'CONFIRMED']).count()
    
    # Panier courant
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Favoris
    try:
        wishlist = request.user.wishlist
    except Wishlist.DoesNotExist:
        wishlist = Wishlist.objects.create(user=request.user)
    
    wishlist_count = wishlist.get_count()
    wishlist_products = wishlist.products.all()[:3]
    
    context = {
        'customer': customer,
        'orders': orders,
        'total_orders': total_orders,
        'total_spent': total_spent,
        'pending_orders': pending_orders,
        'cart': cart,
        'wishlist_count': wishlist_count,
        'wishlist_products': wishlist_products,
    }
    
    return render(request, 'shop/user_dashboard.html', context)




@login_required(login_url='shop:shop_login')
def shop_order_history(request):
    """Historique des commandes"""
    
    orders = request.user.online_orders.all()
    status_filter = request.GET.get('status')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    # Paginer
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'orders': page_obj.object_list,
        'status_filter': status_filter,
    }
    
    return render(request, 'shop/order_history.html', context)




@login_required(login_url='shop:shop_login')
def shop_order_detail(request, order_id):
    """Détails d'une commande"""
    
    order = get_object_or_404(OnlineOrder, id=order_id, user=request.user)
    items = order.items.all()
    
    context = {
        'order': order,
        'items': items,
    }
    
    return render(request, 'shop/order_detail.html', context)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_cancel_order(request, order_id):
    """Annule une commande"""
    
    try:
        order = get_object_or_404(OnlineOrder, id=order_id, user=request.user)
        
        if not order.can_be_cancelled():
            return JsonResponse({
                'success': False,
                'message': 'Cette commande ne peut pas être annulée'
            }, status=400)
        
        order.status = 'CANCELLED'
        order.save()
        
        # Restaurer le stock
        for item in order.items.all():
            item.product.stock_quantity += item.quantity
            item.product.save()
        
        messages.success(request, 'Commande annulée avec succès')
        
        return JsonResponse({'success': True})
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




# ==================== FAVORIS / WISHLIST ====================




@login_required(login_url='shop:shop_login')
def shop_view_wishlist(request):
    """Affiche la liste de favoris"""
    
    try:
        wishlist = request.user.wishlist
    except Wishlist.DoesNotExist:
        wishlist = Wishlist.objects.create(user=request.user)
    
    products = wishlist.products.all().annotate(
        avg_rating=Coalesce(Avg('reviews__rating'), 0.0, output_field=FloatField()),
        review_count=Count('reviews', distinct=True)
    )
    
    context = {
        'wishlist': wishlist,
        'products': products,
    }
    
    return render(request, 'shop/wishlist.html', context)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_add_to_wishlist(request):
    """Ajoute un produit aux favoris (AJAX)"""
    
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        
        product = get_object_or_404(Product, id=product_id)
        
        try:
            wishlist = request.user.wishlist
        except Wishlist.DoesNotExist:
            wishlist = Wishlist.objects.create(user=request.user)
        
        if wishlist.is_in_wishlist(product):
            wishlist.remove_product(product)
            message = f'{product.name} retiré des favoris'
            in_wishlist = False
        else:
            wishlist.add_product(product)
            message = f'{product.name} ajouté aux favoris'
            in_wishlist = True
        
        return JsonResponse({
            'success': True,
            'message': message,
            'in_wishlist': in_wishlist,
            'wishlist_count': wishlist.get_count(),
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_remove_from_wishlist(request, product_id):
    """Retire un produit des favoris"""
    
    try:
        product = get_object_or_404(Product, id=product_id)
        
        try:
            wishlist = request.user.wishlist
        except Wishlist.DoesNotExist:
            wishlist = Wishlist.objects.create(user=request.user)
        
        wishlist.remove_product(product)
        
        messages.success(request, f'{product.name} retiré des favoris')
        
        return JsonResponse({
            'success': True,
            'wishlist_count': wishlist.get_count(),
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




# ==================== ADRESSES DE LIVRAISON ====================




@login_required(login_url='shop:shop_login')
def shop_manage_addresses(request):
    """Gère les adresses de livraison"""
    
    addresses = request.user.shipping_addresses.all()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            # Ajouter une nouvelle adresse
            form = ShopShippingAddressForm(request.POST)
            if form.is_valid():
                address = form.save(commit=False)
                address.user = request.user
                address.save()
                messages.success(request, 'Adresse ajoutée avec succès')
            else:
                messages.error(request, 'Erreur lors de l\'ajout de l\'adresse')
        
        elif action == 'set_default':
            # Définir comme adresse par défaut
            address_id = request.POST.get('address_id')
            address = get_object_or_404(ShippingAddress, id=address_id, user=request.user)
            
            # Retirer le défaut des autres
            request.user.shipping_addresses.update(is_default=False)
            
            # Définir comme défaut
            address.is_default = True
            address.save()
            messages.success(request, 'Adresse définie comme adresse par défaut')
        
        elif action == 'delete':
            # Supprimer une adresse
            address_id = request.POST.get('address_id')
            address = get_object_or_404(ShippingAddress, id=address_id, user=request.user)
            address.delete()
            messages.success(request, 'Adresse supprimée')
        
        return redirect('shop:manage_addresses')
    
    form = ShopShippingAddressForm()
    context = {
        'addresses': addresses,
        'form': form,
    }
    
    return render(request, 'shop/manage_addresses.html', context)




# ==================== AVIS PRODUITS ====================




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_add_product_review(request, product_id):
    """Ajoute un avis produit"""
    
    try:
        product = get_object_or_404(Product, id=product_id)
        
        try:
            customer = request.user.customer_profile
        except Customer.DoesNotExist:
            customer = Customer.objects.create(user=request.user)
        
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()
        
        # Validation
        if rating < 1 or rating > 5:
            return JsonResponse({'success': False, 'message': 'Note invalide'}, status=400)
        
        if len(comment) > 1000:
            return JsonResponse({'success': False, 'message': 'Commentaire trop long (max 1000 caractères)'}, status=400)
        
        # Vérifier que l'utilisateur a acheté le produit
        has_purchased = OnlineOrderItem.objects.filter(
            product=product,
            order__user=request.user,
            order__status__in=['DELIVERED', 'SHIPPED']
        ).exists()
        
        if not has_purchased:
            return JsonResponse({
                'success': False,
                'message': 'Vous pouvez uniquement évaluer les produits que vous avez achetés'
            }, status=403)
        
        # Créer ou mettre à jour l'avis
        review, created = ProductReview.objects.update_or_create(
            product=product,
            customer=customer,
            defaults={
                'rating': rating,
                'comment': comment,
                'is_verified': True,  # Auto-vérification puisque l'achat est vérifié
            }
        )
        
        message = 'Avis ajouté' if created else 'Avis mis à jour'
        
        return JsonResponse({
            'success': True,
            'message': message,
        })
    
    except ValueError:
        return JsonResponse({'success': False, 'message': 'Données invalides'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




@login_required(login_url='shop:shop_login')
@require_http_methods(["POST"])
def shop_mark_review_helpful(request, review_id):
    """Marque un avis comme utile"""
    
    try:
        review = get_object_or_404(ProductReview, id=review_id)
        review.helpful_count += 1
        review.save()
        
        return JsonResponse({
            'success': True,
            'helpful_count': review.helpful_count,
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)




# ==================== PROFILS ====================




@login_required(login_url='shop:shop_login')
def shop_user_profile(request):
    """Profil utilisateur"""
    
    try:
        customer = request.user.customer_profile
    except Customer.DoesNotExist:
        customer = Customer.objects.create(user=request.user)
    
    if request.method == 'POST':
        from .forms import CustomerProfileForm
        form = CustomerProfileForm(request.POST, request.FILES, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès')
            return redirect('shop:user_profile')
    else:
        from .forms import CustomerProfileForm
        form = CustomerProfileForm(instance=customer)
    
    context = {
        'customer': customer,
        'form': form,
    }
    
    return render(request, 'shop/user_profile.html', context)




# ==================== STATISTIQUES ====================




def shop_get_stats(request):
    """Retourne les stats de la boutique (AJAX)"""
    
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Non authentifié'}, status=403)
    
    cart, _ = Cart.objects.get_or_create(user=request.user)
    
    try:
        wishlist = request.user.wishlist
        wishlist_count = wishlist.get_count()
    except Wishlist.DoesNotExist:
        wishlist_count = 0
    
    try:
        customer = request.user.customer_profile
        loyalty_points = customer.loyalty_points
    except Customer.DoesNotExist:
        loyalty_points = 0
    
    return JsonResponse({
        'success': True,
        'cart_count': cart.get_items_count(),
        'cart_total': str(cart.total),
        'wishlist_count': wishlist_count,
        'loyalty_points': loyalty_points,
    })
