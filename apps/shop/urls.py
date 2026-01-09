from django.urls import path
from . import views




app_name = 'shop'




urlpatterns = [
    # ==================== SHOP HOME & PRODUCTS ====================
    path('', views.ShopHomeView.as_view(), name='shop_home'),
    path('product/<int:product_id>/', views.ShopProductDetailView.as_view(), name='product_detail'),
    
    # ==================== SHOP AUTHENTIFICATION ====================
    path('login/', views.ShopUserLoginView.as_view(), name='shop_login'),
    path('register/', views.ShopUserRegisterView.as_view(), name='shop_register'),
    path('logout/', views.shop_user_logout, name='shop_logout'),
    
    # ==================== SHOP PANIER ====================
    path('cart/', views.shop_view_cart, name='view_cart'),
    path('cart/add/', views.shop_add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.shop_update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:item_id>/', views.shop_remove_from_cart, name='remove_from_cart'),
    path('cart/clear/', views.shop_clear_cart, name='clear_cart'),
    
    # ==================== SHOP CHECKOUT & ORDERS ====================
    path('checkout/', views.shop_checkout, name='checkout'),
    path('order-confirmation/<int:order_id>/', views.shop_order_confirmation, name='order_confirmation'),
    path('order/<int:order_id>/', views.shop_order_detail, name='order_detail'),
    path('order/<int:order_id>/cancel/', views.shop_cancel_order, name='cancel_order'),
    
    # ==================== SHOP USER DASHBOARD ====================
    path('dashboard/', views.shop_user_dashboard, name='user_dashboard'),
    path('orders/', views.shop_order_history, name='order_history'),
    path('profile/', views.shop_user_profile, name='user_profile'),
    path('stats/', views.shop_get_stats, name='get_shop_stats'),
    
    # ==================== SHOP FAVORIS / WISHLIST ====================
    path('wishlist/', views.shop_view_wishlist, name='view_wishlist'),
    path('wishlist/add/', views.shop_add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.shop_remove_from_wishlist, name='remove_from_wishlist'),
    
    # ==================== SHOP ADRESSES ====================
    path('addresses/', views.shop_manage_addresses, name='manage_addresses'),
    
    # ==================== SHOP AVIS PRODUITS ====================
    path('product/<int:product_id>/review/add/', views.shop_add_product_review, name='add_product_review'),
    path('review/<int:review_id>/helpful/', views.shop_mark_review_helpful, name='mark_review_helpful'),
]
