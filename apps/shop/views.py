# apps/shop/views.py

from django.views.generic import TemplateView, DetailView
from apps.core.models import Product, Category
from django.db.models import Q, Avg, Count, FloatField
from django.db.models.functions import Coalesce


class ShopHomeView(TemplateView):
    template_name = 'shop/shop_home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        
        # Récupération des filtres
        search_query = self.request.GET.get('q', '').strip()
        category_id = self.request.GET.get('category', '')
        
        # Requête de base - produits actifs avec annotations
        base_products = Product.objects.filter(status=Product.Status.ACTIVE).annotate(
            avg_rating=Coalesce(Avg('reviews__rating'), 0.0, output_field=FloatField()),
            review_count=Count('reviews', distinct=True)
        )
        
        # Filtrer par recherche si applicable
        if search_query:
            base_products = base_products.filter(
                Q(name__icontains=search_query) | 
                Q(category__name__icontains=search_query)
            )
        
        # Grouper par catégorie
        categories = Category.objects.all().order_by('name')
        
        # Créer un dictionnaire avec les produits pour chaque catégorie
        categories_with_products = []
        for category in categories:
            category_products = base_products.filter(category=category).order_by(
                '-review_count', '-created_at'
            )
            if category_products.exists():
                categories_with_products.append({
                    'category': category,
                    'products': category_products
                })
        
        # Si une catégorie est sélectionnée, filtrer les catégories à afficher
        displayed_categories = categories_with_products
        if category_id:
            try:
                selected_cat_id = int(category_id)
                displayed_categories = [
                    cat_data for cat_data in categories_with_products 
                    if cat_data['category'].id == selected_cat_id
                ]
            except (ValueError, TypeError):
                pass
        
        ctx.update({
            'categories_with_products': displayed_categories,
            'all_categories': categories,
            'search_query': search_query,
            'selected_category': category_id,
        })
        
        return ctx


class ProductDetailView(DetailView):
    model = Product
    template_name = 'shop/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        product = self.get_object()
        
        # Recuperer les avis
        reviews = product.reviews.all().order_by('-created_at')
        avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
        
        ctx.update({
            'reviews': reviews,
            'avg_rating': avg_rating,
            'review_count': reviews.count(),
        })
        
        return ctx
