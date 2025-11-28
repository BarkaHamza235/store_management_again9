# apps/shop/urls.py

from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.ShopHomeView.as_view(), name='shop_home'),
    path('product/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
]
