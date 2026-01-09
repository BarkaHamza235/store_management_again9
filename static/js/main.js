// Store Manager - Scripts JavaScript


document.addEventListener('DOMContentLoaded', function() {
    // Initialisation de l'application
    initializeApp();


    // === NOUVELLE FONCTION : Vérification périodique du stock ===
    setInterval(() => {
        const cells = document.querySelectorAll('.stock-indicator');
        const productIds = Array.from(cells).map(el => el.id.split('-')[1]);
        if (productIds.length === 0) return;


        fetch('/core/api/bulk-stock-check/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ product_ids: productIds })
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                Object.entries(data.stock_info).forEach(([id, info]) => {
                    updateStockDisplay(id, info.stock_quantity);
                });
            }
        })
        .catch(console.error);
    }, 10000); // vérification toutes les 10s
});


function initializeApp() {
    // Gestion des alertes automatiques
    handleAlerts();


    // Animation des éléments
    animateElements();


    // Gestion du responsive
    handleResponsive();


    // Confirmation des actions destructives
    handleConfirmations();


    // Raccourcis clavier globaux
    handleGlobalKeyboardShortcuts();
}


// Gestion automatique des alertes
function handleAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');


    alerts.forEach(alert => {
        // Animation d'entrée
        alert.style.opacity = '0';
        alert.style.transform = 'translateX(-20px)';


        setTimeout(() => {
            alert.style.transition = 'all 0.5s ease';
            alert.style.opacity = '1';
            alert.style.transform = 'translateX(0)';
        }, 100);


        // Fermeture automatique après 5 secondes pour les messages de succès
        if (alert.classList.contains('alert-success')) {
            setTimeout(() => {
                if (alert && alert.parentNode) {
                    alert.style.opacity = '0';
                    alert.style.transform = 'translateX(20px)';


                    setTimeout(() => {
                        if (alert && alert.parentNode) {
                            alert.remove();
                        }
                    }, 500);
                }
            }, 5000);
        }
    });
}


// Animation des éléments au scroll
function animateElements() {
    const cards = document.querySelectorAll('.card, .glass');


    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animation = 'fadeIn 0.6s ease-in-out';
            }
        });
    });


    cards.forEach(card => {
        observer.observe(card);
    });
}


// Gestion responsive
function handleResponsive() {
    const sidebar = document.querySelector('.sidebar');
    const toggleBtn = document.getElementById('sidebar-toggle');


    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }


    // Fermeture automatique du sidebar sur mobile après clic
    if (window.innerWidth <= 768) {
        const sidebarLinks = document.querySelectorAll('.sidebar .nav-link');
        sidebarLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (sidebar) {
                    sidebar.classList.remove('show');
                }
            });
        });
    }
}


// Confirmation des actions destructives
function handleConfirmations() {
    const dangerButtons = document.querySelectorAll('.btn-danger, [data-confirm]');


    dangerButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 'Êtes-vous sûr de vouloir effectuer cette action ?';
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}


// Raccourcis clavier globaux
function handleGlobalKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl+/ pour afficher l'aide
        if (e.ctrlKey && e.key === '/') {
            e.preventDefault();
            showHelpModal();
        }


        // Echap pour fermer les modales
        if (e.key === 'Escape') {
            const modals = document.querySelectorAll('.modal.show');
            modals.forEach(modal => {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) {
                    modalInstance.hide();
                }
            });
        }
    });
}


// Afficher l'aide
function showHelpModal() {
    // Créer une modale d'aide dynamique
    const helpContent = `
        <div class="modal fade" id="helpModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-question-circle me-2"></i>Aide
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <h6>Raccourcis clavier :</h6>
                        <ul>
                            <li><kbd>Ctrl</kbd> + <kbd>/</kbd> - Afficher cette aide</li>
                            <li><kbd>Esc</kbd> - Fermer les modales</li>
                            <li><kbd>F4</kbd> - Focus sur la recherche (page caisse)</li>
                            <li><kbd>F12</kbd> - Finaliser la vente (page caisse)</li>
                        </ul>
                        <h6>Navigation :</h6>
                        <ul>
                            <li>Utilisez les menus latéraux pour naviguer</li>
                            <li>Les notifications se ferment automatiquement</li>
                            <li>Confirmez les actions destructives</li>
                        </ul>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Fermer</button>
                    </div>
                </div>
            </div>
        </div>
    `;


    // Supprimer l'ancienne modale si elle existe
    const existingModal = document.getElementById('helpModal');
    if (existingModal) {
        existingModal.remove();
    }


    // Ajouter la nouvelle modale
    document.body.insertAdjacentHTML('beforeend', helpContent);
    const helpModal = new bootstrap.Modal(document.getElementById('helpModal'));
    helpModal.show();
}


// Utilitaires pour les formulaires
function validateForm(formElement) {
    const requiredFields = formElement.querySelectorAll('[required]');
    let isValid = true;


    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    });


    return isValid;
}


// Fonction pour afficher les notifications toast
function showToast(message, type = 'info') {
    // Icône selon le type
    const iconMap = {
        success: 'fa-check-circle',
        danger:  'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info:    'fa-info-circle'
    };
    const iconClass = iconMap[type] || iconMap.info;


    const toastHtml = `
        <div class="toast show align-items-center text-white bg-${type} border-0 rounded-pill shadow-lg" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <i class="fas ${iconClass} me-2 ms-3"></i>
                <div class="toast-body me-3">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Fermer"></button>
            </div>
        </div>
    `;


    // Créer un conteneur de toast s'il n'existe pas
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }


    // Ajouter le toast
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = toastContainer.lastElementChild;
    const bsToast = new bootstrap.Toast(toastElement, { delay: 5000 });
    bsToast.show();


    // Supprimer le toast après fermeture
    toastElement.addEventListener('hidden.bs.toast', () => toastElement.remove());
}


// Fonction globale pour confirmer la déconnexion
function confirmLogout() {
    return confirm('Êtes-vous sûr de vouloir vous déconnecter ?');
}


// Utilitaire pour récupérer un cookie
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        document.cookie.split(';').forEach(c => {
            const [k, v] = c.trim().split('=');
            if (k === name) cookieValue = decodeURIComponent(v);
        });
    }
    return cookieValue;
}


// Export des fonctions pour utilisation globale
window.showToast = showToast;
window.validateForm = validateForm;
window.confirmLogout = confirmLogout;



// ===== PETITS SLIDES À DROITE =====
let carouselIndex = 0;

function carouselSlide(index) {
  const slides = document.querySelectorAll('.carousel-slide');
  const dots = document.querySelectorAll('.dot');
  
  carouselIndex = index;
  
  slides.forEach(slide => slide.classList.remove('active'));
  dots.forEach(dot => dot.classList.remove('active'));
  
  slides[carouselIndex].classList.add('active');
  dots[carouselIndex].classList.add('active');
}

// Auto-change slide every 4 seconds
setInterval(() => {
  carouselIndex = (carouselIndex + 1) % document.querySelectorAll('.carousel-slide').length;
  carouselSlide(carouselIndex);
}, 5000);


// ===== SECTION SHOP - ANIMATIONS ET FILTRES =====

// ===== SCROLL À LA SECTION PRODUITS (S'EXÉCUTE AU CHARGEMENT) =====
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', function() {
    if (sessionStorage.getItem('scrollToProducts')) {
      sessionStorage.removeItem('scrollToProducts');
      setTimeout(() => {
        const productsSection = document.querySelector('.products-section');
        if (productsSection) {
          productsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }, 300);
    }
  });
} else {
  // Si le DOM est déjà chargé
  if (sessionStorage.getItem('scrollToProducts')) {
    sessionStorage.removeItem('scrollToProducts');
    setTimeout(() => {
      const productsSection = document.querySelector('.products-section');
      if (productsSection) {
        productsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }, 300);
  }
}

// ===== FILTRE CATÉGORIES - REDIRECTION AVEC ANIMATION =====
document.addEventListener('DOMContentLoaded', function() {
  const categoryFilter = document.getElementById('category-filter');
  const sortFilter = document.querySelector('select[name="sort"]');
  
  if (!categoryFilter || !sortFilter) return;

  categoryFilter.addEventListener('change', function(e) {
    e.preventDefault();
    e.stopPropagation();
    
    const categoryId = this.value;
    const sortValue = sortFilter.value;
    
    let url = '?';
    if (categoryId) url += 'category=' + categoryId;
    if (sortValue) url += (categoryId ? '&' : '') + 'sort=' + sortValue;
    
    sessionStorage.setItem('scrollToProducts', 'true');
    
    setTimeout(() => {
      window.location.href = url;
    }, 300);
  });

  sortFilter.addEventListener('change', function(e) {
    e.preventDefault();
    e.stopPropagation();
    
    const sortValue = this.value;
    const categoryId = categoryFilter.value;
    
    let url = '?';
    if (categoryId) url += 'category=' + categoryId;
    if (sortValue) url += (categoryId ? '&' : '') + 'sort=' + sortValue;
    
    sessionStorage.setItem('scrollToProducts', 'true');
    
    setTimeout(() => {
      window.location.href = url;
    }, 300);
  });
});

// ===== NAVIGATION PRODUIT AVEC ANIMATION =====
document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.product-card-carousel').forEach(card => {
    card.style.cursor = 'pointer';
    card.addEventListener('click', function(e) {
      if (!e.target.closest('.add-to-cart-btn')) {
        const productUrl = this.getAttribute('data-product-url');
        if (productUrl) {
          setTimeout(() => {
            window.location.href = productUrl;
          }, 300);
        }
      }
    });
  });
});

// ===== SLIDER AUTOMATIQUE POUR LA BOUTIQUE EN LIGNE =====
document.addEventListener('DOMContentLoaded', function() {
  const slides = document.querySelectorAll('.slide');
  const dots = document.querySelectorAll('.dot');
  
  if (slides.length === 0) return;

  let currentSlide = 0;
  const totalSlides = slides.length;

  function showSlide(index) {
    slides.forEach(slide => slide.classList.remove('active'));
    dots.forEach(dot => dot.classList.remove('active'));
    
    slides[index].classList.add('active');
    dots[index].classList.add('active');
  }

  function nextSlide() {
    currentSlide = (currentSlide + 1) % totalSlides;
    showSlide(currentSlide);
  }

  let autoPlayInterval = setInterval(nextSlide, 3000);

  dots.forEach((dot, index) => {
    dot.addEventListener('click', () => {
      currentSlide = index;
      showSlide(currentSlide);
      clearInterval(autoPlayInterval);
      setTimeout(() => {
        autoPlayInterval = setInterval(nextSlide, 3000);
      }, 10000);
    });
  });

  const prevBtn = document.querySelector('.slider-btn-prev');
  const nextBtn = document.querySelector('.slider-btn-next');

  if (prevBtn) {
    prevBtn.addEventListener('click', () => {
      currentSlide = (currentSlide - 1 + totalSlides) % totalSlides;
      showSlide(currentSlide);
      clearInterval(autoPlayInterval);
      setTimeout(() => {
        autoPlayInterval = setInterval(nextSlide, 3000);
      }, 10000);
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener('click', () => {
      nextSlide();
      clearInterval(autoPlayInterval);
      setTimeout(() => {
        autoPlayInterval = setInterval(nextSlide, 3000);
      }, 10000);
    });
  }
});

// ===== CARROUSEL HORIZONTAL PAR CATÉGORIES =====
function scrollCarousel(button, direction) {
  const wrapper = button.closest('.carousel-wrapper');
  if (!wrapper) return;
  
  const carousel = wrapper.querySelector('.products-carousel');
  if (!carousel) return;
  
  const scrollAmount = 240 * direction;
  carousel.scrollBy({
    left: scrollAmount,
    behavior: 'smooth'
  });
}

// ===== AJOUTER AU PANIER (AJAX - EVENT DELEGATION) =====
function initAddToCart() {
    // Utiliser la délégation d'événements sur le document
    document.addEventListener('click', async (e) => {
        const btn = e.target.closest('.add-to-cart-btn');
        if (!btn) return; // Sortir si ce n'est pas le bon élément
        
        e.preventDefault();
        e.stopPropagation();
        
        // Ignorer les boutons désactivés
        if (btn.disabled) return;
        
        const productId = btn.getAttribute('data-product-id');
        const quantity = 1;
        
        if (!productId) {
            showToast('Erreur: ID produit manquant', 'danger');
            return;
        }
        
        // Désactiver le bouton pendant la requête
        btn.disabled = true;
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Ajout en cours...';
        
        try {
            const response = await fetch('/shop/cart/add/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                showToast(data.message, 'success');
                // Mettre à jour le compteur du panier
                updateCartCount(data.cart_count);
                
                // Animation du bouton
                btn.innerHTML = '<i class="fas fa-check"></i> Ajouté !';
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 2000);
            } else {
                showToast('Erreur: ' + data.message, 'danger');
                btn.innerHTML = originalText;
                btn.disabled = false;
            }
        } catch (error) {
            console.error('Erreur:', error);
            showToast('Erreur lors de l\'ajout au panier', 'danger');
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
}// Store Manager - Scripts JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialisation de l'application
    initializeApp();

    // === NOUVELLE FONCTION : Vérification périodique du stock ===
    setInterval(() => {
        const cells = document.querySelectorAll('.stock-indicator');
        const productIds = Array.from(cells).map(el => el.id.split('-')[1]);
        if (productIds.length === 0) return;

        fetch('/core/api/bulk-stock-check/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ product_ids: productIds })
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                Object.entries(data.stock_info).forEach(([id, info]) => {
                    updateStockDisplay(id, info.stock_quantity);
                });
            }
        })
        .catch(console.error);
    }, 10000); // vérification toutes les 10s
});

function initializeApp() {
    // Gestion des alertes automatiques
    handleAlerts();

    // Animation des éléments
    animateElements();

    // Gestion du responsive
    handleResponsive();

    // Confirmation des actions destructives
    handleConfirmations();

    // Raccourcis clavier globaux
    handleGlobalKeyboardShortcuts();

    // ✅ Initialiser l'ajout au panier
    initAddToCart();
}

// Gestion automatique des alertes
function handleAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');

    alerts.forEach(alert => {
        // Animation d'entrée
        alert.style.opacity = '0';
        alert.style.transform = 'translateX(-20px)';

        setTimeout(() => {
            alert.style.transition = 'all 0.5s ease';
            alert.style.opacity = '1';
            alert.style.transform = 'translateX(0)';
        }, 100);

        // Fermeture automatique après 5 secondes pour les messages de succès
        if (alert.classList.contains('alert-success')) {
            setTimeout(() => {
                if (alert && alert.parentNode) {
                    alert.style.opacity = '0';
                    alert.style.transform = 'translateX(20px)';

                    setTimeout(() => {
                        if (alert && alert.parentNode) {
                            alert.remove();
                        }
                    }, 500);
                }
            }, 5000);
        }
    });
}

// Animation des éléments au scroll
function animateElements() {
    const cards = document.querySelectorAll('.card, .glass');

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animation = 'fadeIn 0.6s ease-in-out';
            }
        });
    });

    cards.forEach(card => {
        observer.observe(card);
    });
}

// Gestion responsive
function handleResponsive() {
    const sidebar = document.querySelector('.sidebar');
    const toggleBtn = document.getElementById('sidebar-toggle');

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }

    // Fermeture automatique du sidebar sur mobile après clic
    if (window.innerWidth <= 768) {
        const sidebarLinks = document.querySelectorAll('.sidebar .nav-link');
        sidebarLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (sidebar) {
                    sidebar.classList.remove('show');
                }
            });
        });
    }
}

// Confirmation des actions destructives
function handleConfirmations() {
    const dangerButtons = document.querySelectorAll('.btn-danger, [data-confirm]');

    dangerButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 'Êtes-vous sûr de vouloir effectuer cette action ?';
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}

// Raccourcis clavier globaux
function handleGlobalKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl+/ pour afficher l'aide
        if (e.ctrlKey && e.key === '/') {
            e.preventDefault();
            showHelpModal();
        }

        // Echap pour fermer les modales
        if (e.key === 'Escape') {
            const modals = document.querySelectorAll('.modal.show');
            modals.forEach(modal => {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) {
                    modalInstance.hide();
                }
            });
        }
    });
}

// Afficher l'aide
function showHelpModal() {
    // Créer une modale d'aide dynamique
    const helpContent = `
        <div class="modal fade" id="helpModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-question-circle me-2"></i>Aide
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <h6>Raccourcis clavier :</h6>
                        <ul>
                            <li><kbd>Ctrl</kbd> + <kbd>/</kbd> - Afficher cette aide</li>
                            <li><kbd>Esc</kbd> - Fermer les modales</li>
                            <li><kbd>F4</kbd> - Focus sur la recherche (page caisse)</li>
                            <li><kbd>F12</kbd> - Finaliser la vente (page caisse)</li>
                        </ul>
                        <h6>Navigation :</h6>
                        <ul>
                            <li>Utilisez les menus latéraux pour naviguer</li>
                            <li>Les notifications se ferment automatiquement</li>
                            <li>Confirmez les actions destructives</li>
                        </ul>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Fermer</button>
                    </div>
                </div>
            </div>
        </div>
    `;

    // Supprimer l'ancienne modale si elle existe
    const existingModal = document.getElementById('helpModal');
    if (existingModal) {
        existingModal.remove();
    }

    // Ajouter la nouvelle modale
    document.body.insertAdjacentHTML('beforeend', helpContent);
    const helpModal = new bootstrap.Modal(document.getElementById('helpModal'));
    helpModal.show();
}

// Utilitaires pour les formulaires
function validateForm(formElement) {
    const requiredFields = formElement.querySelectorAll('[required]');
    let isValid = true;

    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    });

    return isValid;
}

// Fonction pour afficher les notifications toast
function showToast(message, type = 'info') {
    // Icône selon le type
    const iconMap = {
        success: 'fa-check-circle',
        danger:  'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info:    'fa-info-circle'
    };
    const iconClass = iconMap[type] || iconMap.info;

    const toastHtml = `
        <div class="toast show align-items-center text-white bg-${type} border-0 rounded-pill shadow-lg" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <i class="fas ${iconClass} me-2 ms-3"></i>
                <div class="toast-body me-3">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Fermer"></button>
            </div>
        </div>
    `;

    // Créer un conteneur de toast s'il n'existe pas
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }

    // Ajouter le toast
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = toastContainer.lastElementChild;
    const bsToast = new bootstrap.Toast(toastElement, { delay: 5000 });
    bsToast.show();

    // Supprimer le toast après fermeture
    toastElement.addEventListener('hidden.bs.toast', () => toastElement.remove());
}

// Fonction globale pour confirmer la déconnexion
function confirmLogout() {
    return confirm('Êtes-vous sûr de vouloir vous déconnecter ?');
}

// Utilitaire pour récupérer un cookie
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        document.cookie.split(';').forEach(c => {
            const [k, v] = c.trim().split('=');
            if (k === name) cookieValue = decodeURIComponent(v);
        });
    }
    return cookieValue;
}

// ===== AJOUTER AU PANIER (AJAX - EVENT DELEGATION) =====
function initAddToCart() {
    // Utiliser la délégation d'événements sur le document
    document.addEventListener('click', async (e) => {
        const btn = e.target.closest('.add-to-cart-btn');
        if (!btn) return; // Sortir si ce n'est pas le bon élément
        
        e.preventDefault();
        e.stopPropagation();
        
        // Ignorer les boutons désactivés
        if (btn.disabled) return;
        
        const productId = btn.getAttribute('data-product-id');
        const quantity = 1;
        
        if (!productId) {
            showToast('Erreur: ID produit manquant', 'danger');
            return;
        }
        
        // Désactiver le bouton pendant la requête
        btn.disabled = true;
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Ajout en cours...';
        
        try {
            const response = await fetch('/shop/cart/add/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                showToast(data.message, 'success');
                // Mettre à jour le compteur du panier
                updateCartCount(data.cart_count);
                
                // Animation du bouton
                btn.innerHTML = '<i class="fas fa-check"></i> Ajouté !';
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 2000);
            } else {
                showToast('Erreur: ' + data.message, 'danger');
                btn.innerHTML = originalText;
                btn.disabled = false;
            }
        } catch (error) {
            console.error('Erreur:', error);
            showToast('Erreur lors de l\'ajout au panier', 'danger');
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
}

// Mettre à jour le compteur du panier
function updateCartCount(count) {
    const cartCount = document.querySelector('.cart-count');
    if (cartCount) {
        cartCount.textContent = count;
    }
}

// Export des fonctions pour utilisation globale
window.showToast = showToast;
window.validateForm = validateForm;
window.confirmLogout = confirmLogout;


// ===== SCROLL À LA SECTION PRODUITS (S'EXÉCUTE AU CHARGEMENT) =====
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', function() {
    if (sessionStorage.getItem('scrollToProducts')) {
      sessionStorage.removeItem('scrollToProducts');
      setTimeout(() => {
        const productsSection = document.querySelector('.products-section');
        if (productsSection) {
          productsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }, 300);
    }
  });
} else {
  // Si le DOM est déjà chargé
  if (sessionStorage.getItem('scrollToProducts')) {
    sessionStorage.removeItem('scrollToProducts');
    setTimeout(() => {
      const productsSection = document.querySelector('.products-section');
      if (productsSection) {
        productsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }, 300);
  }
}

// ===== FILTRE CATÉGORIES - REDIRECTION AVEC ANIMATION =====
document.addEventListener('DOMContentLoaded', function() {
  const categoryFilter = document.getElementById('category-filter');
  const sortFilter = document.querySelector('select[name="sort"]');
  
  if (!categoryFilter || !sortFilter) return;

  categoryFilter.addEventListener('change', function(e) {
    e.preventDefault();
    e.stopPropagation();
    
    const categoryId = this.value;
    const sortValue = sortFilter.value;
    
    let url = '?';
    if (categoryId) url += 'category=' + categoryId;
    if (sortValue) url += (categoryId ? '&' : '') + 'sort=' + sortValue;
    
    sessionStorage.setItem('scrollToProducts', 'true');
    
    setTimeout(() => {
      window.location.href = url;
    }, 300);
  });

  sortFilter.addEventListener('change', function(e) {
    e.preventDefault();
    e.stopPropagation();
    
    const sortValue = this.value;
    const categoryId = categoryFilter.value;
    
    let url = '?';
    if (categoryId) url += 'category=' + categoryId;
    if (sortValue) url += (categoryId ? '&' : '') + 'sort=' + sortValue;
    
    sessionStorage.setItem('scrollToProducts', 'true');
    
    setTimeout(() => {
      window.location.href = url;
    }, 300);
  });
});

// ===== NAVIGATION PRODUIT AVEC ANIMATION =====
document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.product-card-carousel').forEach(card => {
    card.style.cursor = 'pointer';
    card.addEventListener('click', function(e) {
      if (!e.target.closest('.add-to-cart-btn')) {
        const productUrl = this.getAttribute('data-product-url');
        if (productUrl) {
          setTimeout(() => {
            window.location.href = productUrl;
          }, 300);
        }
      }
    });
  });
});

// ===== SLIDER AUTOMATIQUE POUR LA BOUTIQUE EN LIGNE =====
document.addEventListener('DOMContentLoaded', function() {
  const slides = document.querySelectorAll('.slide');
  const dots = document.querySelectorAll('.dot');
  
  if (slides.length === 0) return;

  let currentSlide = 0;
  const totalSlides = slides.length;

  function showSlide(index) {
    slides.forEach(slide => slide.classList.remove('active'));
    dots.forEach(dot => dot.classList.remove('active'));
    
    slides[index].classList.add('active');
    dots[index].classList.add('active');
  }

  function nextSlide() {
    currentSlide = (currentSlide + 1) % totalSlides;
    showSlide(currentSlide);
  }

  let autoPlayInterval = setInterval(nextSlide, 3000);

  dots.forEach((dot, index) => {
    dot.addEventListener('click', () => {
      currentSlide = index;
      showSlide(currentSlide);
      clearInterval(autoPlayInterval);
      setTimeout(() => {
        autoPlayInterval = setInterval(nextSlide, 3000);
      }, 10000);
    });
  });

  const prevBtn = document.querySelector('.slider-btn-prev');
  const nextBtn = document.querySelector('.slider-btn-next');

  if (prevBtn) {
    prevBtn.addEventListener('click', () => {
      currentSlide = (currentSlide - 1 + totalSlides) % totalSlides;
      showSlide(currentSlide);
      clearInterval(autoPlayInterval);
      setTimeout(() => {
        autoPlayInterval = setInterval(nextSlide, 3000);
      }, 10000);
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener('click', () => {
      nextSlide();
      clearInterval(autoPlayInterval);
      setTimeout(() => {
        autoPlayInterval = setInterval(nextSlide, 3000);
      }, 10000);
    });
  }
});

// ===== CARROUSEL HORIZONTAL PAR CATÉGORIES =====
function scrollCarousel(button, direction) {
  const wrapper = button.closest('.carousel-wrapper');
  if (!wrapper) return;
  
  const carousel = wrapper.querySelector('.products-carousel');
  if (!carousel) return;
  
  const scrollAmount = 240 * direction;
  carousel.scrollBy({
    left: scrollAmount,
    behavior: 'smooth'
  });
}


// ===== AJOUTER AU PANIER (AJAX - EVENT DELEGATION) =====
function initAddToCart() {
    document.addEventListener('click', async (e) => {
        const btn = e.target.closest('button.add-to-cart-btn');
        if (!btn) return;
        
        e.preventDefault();
        e.stopPropagation();
        
        if (btn.disabled) return;
        
        const productId = btn.getAttribute('data-product-id');
        const quantity = parseInt(btn.getAttribute('data-quantity')) || 1;
        
        if (!productId) {
            showToast('Erreur: ID produit manquant', 'danger');
            console.error('❌ Product ID manquant');
            return;
        }
        
        btn.disabled = true;
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Ajout en cours...';
        
        try {
            console.log('🔵 Envoi requête avec productId:', productId, 'quantity:', quantity);
            
            const response = await fetch('/shop/cart/add/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({
                    product_id: parseInt(productId),
                    quantity: quantity
                })
            });
            
            console.log('🔵 Status:', response.status);
            console.log('🔵 Content-Type:', response.headers.get('content-type'));
            
            // Vérifier le status de la réponse
            if (!response.ok && response.status !== 400 && response.status !== 500) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const text = await response.text();
            console.log('🔵 Réponse brute:', text.substring(0, 200));
            
            // Vérifier que c'est du JSON
            if (!text.startsWith('{') && !text.startsWith('[')) {
                console.error('❌ Réponse n\'est pas du JSON');
                showToast('Erreur: Réponse serveur invalide', 'danger');
                btn.innerHTML = originalText;
                btn.disabled = false;
                return;
            }
            
            let data;
            try {
                data = JSON.parse(text);
                console.log('🔵 Data parsed:', data);
            } catch (parseError) {
                console.error('❌ Erreur parse JSON:', parseError);
                console.error('❌ Réponse brute:', text);
                showToast('Erreur serveur (réponse invalide)', 'danger');
                btn.innerHTML = originalText;
                btn.disabled = false;
                return;
            }
            
            if (data.success) {
                console.log('✅ Succès! cart_count:', data.cart_count);
                showToast(data.message, 'success');
                updateCartCount(data.cart_count);
                
                btn.innerHTML = '<i class="fas fa-check"></i> Ajouté !';
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 2000);
            } else {
                console.log('❌ Erreur retournée:', data.message);
                showToast('Erreur: ' + data.message, 'danger');
                btn.innerHTML = originalText;
                btn.disabled = false;
            }
        } catch (error) {
            console.error('❌ Erreur fetch:', error.message);
            showToast('Erreur lors de l\'ajout au panier: ' + error.message, 'danger');
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
}

// Mettre à jour le compteur du panier
function updateCartCount(count) {
    const cartCount = document.querySelector('.cart-count');
    if (cartCount) {
        cartCount.textContent = count;
        console.log('🔄 Cart count mis à jour:', count);
    } else {
        console.warn('⚠️ Élément .cart-count non trouvé');
    }
}

