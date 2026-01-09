from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import (
    Customer, Cart, CartItem, ShippingAddress, 
    OnlineOrder, ProductReview, Wishlist, ShopCustomer
)
from apps.core.models import Product
from decimal import Decimal


# ==================== AUTHENTICATION FORMS ====================


class ShopUserRegistrationForm(forms.ModelForm):
    """Formulaire d'inscription pour clients sans User Django"""
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe',
            'minlength': '8'
        }),
        label='Mot de passe',
        help_text='Au moins 8 caractères'
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmer le mot de passe',
        }),
        label='Confirmer le mot de passe'
    )
    
    class Meta:
        model = ShopCustomer
        fields = ('email', 'first_name', 'last_name', 'phone')
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email',
                'required': True
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Téléphone',
            }),
        }
    
    def clean_email(self):
        """Vérifie que l'email n'existe pas déjà"""
        email = self.cleaned_data.get('email')
        if ShopCustomer.objects.filter(email=email).exists():
            raise ValidationError("Un client avec cet email existe déjà.")
        return email
    
    def clean(self):
        """Vérifie que les mots de passe correspondent"""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm:
            if password != password_confirm:
                raise ValidationError("Les mots de passe ne correspondent pas.")
            
            if len(password) < 8:
                raise ValidationError("Le mot de passe doit contenir au moins 8 caractères.")
        
        return cleaned_data
    
    def save(self, commit=True):
        """Sauvegarde avec hash du mot de passe"""
        instance = super().save(commit=False)
        instance.set_password(self.cleaned_data['password'])
        if commit:
            instance.save()
        return instance


class ShopUserLoginForm(forms.Form):
    """Formulaire de connexion pour clients"""
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email',
        }),
        label='Email'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe',
        }),
        label='Mot de passe'
    )
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        label='Se souvenir de moi'
    )
    
    def clean(self):
        """Vérifie les identifiants"""
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')
        
        if email and password:
            try:
                customer = ShopCustomer.objects.get(email=email)
                if not customer.verify_password(password):
                    raise ValidationError("Email ou mot de passe incorrect.")
                if not customer.is_active:
                    raise ValidationError("Ce compte est désactivé.")
            except ShopCustomer.DoesNotExist:
                raise ValidationError("Email ou mot de passe incorrect.")
        
        return cleaned_data


class ShopUserRegistrationFormWithDjango(UserCreationForm):
    """Formulaire d'inscription complet avec User Django"""
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email',
        })
    )
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Prénom',
        })
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom',
        })
    )
    
    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
    
    def clean_email(self):
        """Vérifie que l'email n'existe pas"""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("Un utilisateur avec cet email existe déjà.")
        return email
    
    def save(self, commit=True):
        """Sauvegarde avec email comme username"""
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        if commit:
            user.save()
        return user


# ==================== CUSTOMER PROFILE FORMS ====================


class ShopCustomerProfileForm(forms.ModelForm):
    """Formulaire de profil client"""
    
    class Meta:
        model = Customer
        fields = (
            'date_of_birth', 'gender', 'bio', 'profile_picture',
            'address', 'city', 'postal_code', 'country',
            'newsletter_subscribed', 'notifications_enabled'
        )
        widgets = {
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'gender': forms.Select(attrs={
                'class': 'form-control',
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Biographie',
            }),
            'profile_picture': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Adresse complète',
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ville',
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Code postal',
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Pays',
            }),
            'newsletter_subscribed': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'notifications_enabled': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


# ==================== CART & CHECKOUT FORMS ====================


class ShopAddToCartForm(forms.Form):
    """Formulaire pour ajouter au panier"""
    
    product_id = forms.IntegerField(widget=forms.HiddenInput())
    quantity = forms.IntegerField(
        min_value=1,
        max_value=999,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm',
            'style': 'max-width: 100px;',
        })
    )
    
    def clean_product_id(self):
        """Vérifie que le produit existe"""
        product_id = self.cleaned_data.get('product_id')
        if not Product.objects.filter(id=product_id).exists():
            raise ValidationError("Le produit n'existe pas.")
        return product_id


class ShopUpdateCartItemForm(forms.ModelForm):
    """Formulaire pour mettre à jour un item du panier"""
    
    class Meta:
        model = CartItem
        fields = ['quantity']
        widgets = {
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '999',
            })
        }


class ShopCartCheckoutForm(forms.Form):
    """Formulaire de validation du panier avant paiement"""
    
    shipping_address = forms.ModelChoiceField(
        queryset=ShippingAddress.objects.none(),
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
        }),
        label='Adresse de livraison'
    )
    payment_method = forms.ChoiceField(
        choices=OnlineOrder.PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
        }),
        label='Méthode de paiement'
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Notes supplémentaires (optionnel)',
        }),
        label='Notes'
    )
    
    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['shipping_address'].queryset = user.shipping_addresses.all()


# ==================== SHIPPING ADDRESS FORMS ====================


class ShopShippingAddressForm(forms.ModelForm):
    """Formulaire pour ajouter/modifier une adresse de livraison"""
    
    class Meta:
        model = ShippingAddress
        fields = (
            'address_type', 'full_name', 'phone_number', 'street_address',
            'apartment_address', 'city', 'postal_code', 'country', 'is_default'
        )
        widgets = {
            'address_type': forms.Select(attrs={
                'class': 'form-control',
            }),
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom complet',
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Numéro de téléphone',
            }),
            'street_address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Adresse (rue, numéro)',
            }),
            'apartment_address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Appartement/Bureau (optionnel)',
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ville',
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Code postal',
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Pays',
                'value': 'Sénégal',
            }),
            'is_default': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
    
    def clean_phone_number(self):
        """Vérifie le numéro de téléphone"""
        phone = self.cleaned_data.get('phone_number')
        if phone and len(phone) < 8:
            raise ValidationError("Le numéro de téléphone doit contenir au moins 8 chiffres.")
        return phone


# ==================== ORDER FORMS ====================


class ShopOnlineOrderForm(forms.ModelForm):
    """Formulaire pour créer une commande"""
    
    class Meta:
        model = OnlineOrder
        fields = ['notes']
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Notes (optionnel)',
            })
        }


class ShopOrderCancellationForm(forms.Form):
    """Formulaire pour annuler une commande"""
    
    reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Raison de l\'annulation (optionnel)',
        }),
        required=False,
        label='Raison'
    )
    confirm = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        label='J\'ai compris que cette action est irréversible',
        required=True
    )


# ==================== PRODUCT REVIEW FORMS ====================


class ShopProductReviewForm(forms.ModelForm):
    """Formulaire pour laisser un avis sur un produit"""
    
    class Meta:
        model = ProductReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.RadioSelect(
                choices=ProductReview.RATING_CHOICES,
                attrs={'class': 'form-check-input'}
            ),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Votre avis sur le produit...',
                'maxlength': '1000',
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['comment'].required = False


class ShopReviewFilterForm(forms.Form):
    """Formulaire pour filtrer les avis"""
    
    SORT_CHOICES = [
        ('recent', 'Plus récent'),
        ('helpful', 'Plus utile'),
        ('rating_high', 'Plus haut taux'),
        ('rating_low', 'Plus bas taux'),
    ]
    
    rating_filter = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        choices=[('', 'Tous les taux')] + list(ProductReview.RATING_CHOICES),
        label='Filtrer par taux'
    )
    sort_by = forms.ChoiceField(
        initial='recent',
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        choices=SORT_CHOICES,
        label='Trier par'
    )
    verified_only = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        label='Achats vérifiés uniquement'
    )


# ==================== WISHLIST FORMS ====================


class ShopAddToWishlistForm(forms.Form):
    """Formulaire pour ajouter aux favoris"""
    
    product_id = forms.IntegerField(widget=forms.HiddenInput())
    
    def clean_product_id(self):
        """Vérifie que le produit existe"""
        product_id = self.cleaned_data.get('product_id')
        if not Product.objects.filter(id=product_id).exists():
            raise ValidationError("Le produit n'existe pas.")
        return product_id


# ==================== SEARCH & FILTER FORMS ====================


class ShopProductSearchForm(forms.Form):
    """Formulaire pour rechercher et filtrer les produits"""
    
    PRICE_RANGE_CHOICES = [
        ('', 'Tous les prix'),
        ('0-5000', 'Moins de 5000 FCFA'),
        ('5000-10000', '5000 - 10000 FCFA'),
        ('10000-25000', '10000 - 25000 FCFA'),
        ('25000-50000', '25000 - 50000 FCFA'),
        ('50000+', 'Plus de 50000 FCFA'),
    ]
    
    SORT_CHOICES = [
        ('newest', 'Plus récent'),
        ('price_low', 'Prix: bas à haut'),
        ('price_high', 'Prix: haut à bas'),
        ('rating', 'Meilleure évaluation'),
        ('popular', 'Plus populaire'),
    ]
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Rechercher des produits...',
        }),
        label='Recherche'
    )
    category = forms.ModelChoiceField(
        required=False,
        queryset=Product.objects.values_list('category', flat=True).distinct(),
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        label='Catégorie'
    )
    price_range = forms.ChoiceField(
        required=False,
        choices=PRICE_RANGE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        label='Gamme de prix'
    )
    min_rating = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=5,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1',
            'max': '5',
        }),
        label='Évaluation minimale'
    )
    sort_by = forms.ChoiceField(
        initial='newest',
        choices=SORT_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        label='Trier par'
    )
    in_stock_only = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        label='Uniquement en stock',
        initial=True
    )


# ==================== PAYMENT FORMS ====================


class ShopPaymentForm(forms.Form):
    """Formulaire de paiement sécurisé"""
    
    PAYMENT_METHOD_CHOICES = [
        ('card', 'Carte bancaire'),
        ('cod', 'Paiement à la livraison'),
        ('mobile_money', 'Mobile Money'),
        ('bank_transfer', 'Virement bancaire'),
    ]
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
        }),
        label='Méthode de paiement',
        initial='card'
    )
    
    # Champs pour carte bancaire
    card_number = forms.CharField(
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '1234 5678 9012 3456',
            'data-mask': '0000 0000 0000 0000',
        }),
        label='Numéro de carte'
    )
    cardholder_name = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom du titulaire',
        }),
        label='Nom du titulaire'
    )
    expiry_date = forms.CharField(
        required=False,
        max_length=5,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'MM/AA',
            'data-mask': '00/00',
        }),
        label='Date d\'expiration'
    )
    cvv = forms.CharField(
        required=False,
        max_length=4,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '000',
            'data-mask': '000',
        }),
        label='CVV'
    )
    
    # Champs pour Mobile Money
    mobile_money_number = forms.CharField(
        required=False,
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Numéro Mobile Money',
        }),
        label='Numéro Mobile Money'
    )
    mobile_money_operator = forms.ChoiceField(
        required=False,
        choices=[
            ('orange', 'Orange Money'),
            ('wave', 'Wave'),
            ('free', 'Free Money'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        label='Opérateur'
    )
    
    agree_terms = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        label='J\'accepte les conditions de paiement',
        required=True
    )
    
    def clean(self):
        """Valide les champs selon la méthode de paiement"""
        cleaned_data = super().clean()
        payment_method = cleaned_data.get('payment_method')
        
        if payment_method == 'card':
            card_number = cleaned_data.get('card_number')
            cvv = cleaned_data.get('cvv')
            expiry_date = cleaned_data.get('expiry_date')
            
            if not all([card_number, cvv, expiry_date]):
                raise ValidationError("Veuillez remplir tous les champs de la carte.")
            
            # Validation simple du numéro de carte (Luhn)
            if not self._validate_card_number(card_number):
                raise ValidationError("Le numéro de carte n'est pas valide.")
        
        elif payment_method == 'mobile_money':
            mobile_number = cleaned_data.get('mobile_money_number')
            operator = cleaned_data.get('mobile_money_operator')
            
            if not all([mobile_number, operator]):
                raise ValidationError("Veuillez remplir tous les champs Mobile Money.")
        
        return cleaned_data
    
    @staticmethod
    def _validate_card_number(card_number):
        """Validation basique du numéro de carte (algorithme de Luhn)"""
        card_number = card_number.replace(' ', '')
        if not card_number.isdigit() or len(card_number) < 13:
            return False
        
        def luhn_check(s):
            def digits_of(n):
                return [int(d) for d in str(n)]
            
            digits = digits_of(s)
            odd_digits = digits[-1::-2]
            even_digits = digits[-2::-2]
            
            checksum = sum(odd_digits)
            for d in even_digits:
                checksum += sum(digits_of(d * 2))
            
            return checksum % 10 == 0
        
        return luhn_check(card_number)


# ==================== BACKWARD COMPATIBILITY ALIASES ====================
# Ces alias sont utilisés par views.py pour les imports

ShopUserRegisterForm = ShopUserRegistrationForm
