# apps/accounts/middleware.py

from django.shortcuts import redirect
from django.urls import reverse
from django.utils.deprecation import MiddlewareMixin

class AuthenticationRedirectMiddleware(MiddlewareMixin):
    """
    Middleware pour rediriger les utilisateurs vers le bon dashboard
    selon leur rôle (employé ou client)
    
    - ADMIN/CASHIER → /accounts/ (dashboard employé)
    - CLIENT/None → /shop/ (boutique client)
    """
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        # ❌ Ignorer si l'utilisateur n'est pas authentifié
        if not request.user.is_authenticated:
            return None
        
        # ❌ Ignorer les chemins d'authentification et statiques
        excluded_paths = [
            '/accounts/logout/',
            '/accounts/login/',
            '/shop/login/',
            '/accounts/register/',
            '/static/',
            '/media/',
            '/admin/',
        ]
        
        if any(request.path.startswith(path) for path in excluded_paths):
            return None
        
        # 🔍 Récupérer le rôle de l'utilisateur
        user_role = getattr(request.user, 'role', None)
        
        # 👨‍💼 Si c'est un EMPLOYÉ et il accède au SHOP
        if user_role in ['ADMIN', 'CASHIER']:
            # Rediriger vers le dashboard employé
            if request.path.startswith('/shop/'):
                # Sauf s'il est en train de se déconnecter
                if request.path != '/shop/login/':
                    return redirect(reverse('core:dashboard'))
        
        # 👤 Si c'est un CLIENT et il accède à l'ADMIN
        if user_role is None or user_role == 'CLIENT':
            # Rediriger vers la boutique
            if request.path.startswith('/accounts/'):
                # Sauf s'il est en train de se déconnecter
                if request.path not in ['/accounts/logout/', '/accounts/login/']:
                    return redirect(reverse('shop:shop_home'))
        
        return None
