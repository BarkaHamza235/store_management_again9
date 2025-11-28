// static/js/caisse.js

document.addEventListener('DOMContentLoaded', function() {
  const searchInput        = document.getElementById('product-search');
  const searchBtn          = document.getElementById('search-btn');
  const productList        = document.getElementById('product-list');
  const cartList           = document.getElementById('cart-items');
  const cartCount          = document.getElementById('cart-count');
  const subtotalEl         = document.getElementById('cart-subtotal');
  const taxEl              = document.getElementById('cart-tax');
  const totalEl            = document.getElementById('cart-total');
  const paymentModeBtns    = document.querySelectorAll('[name="payment_mode"]');
  const cashFields         = document.getElementById('cash-fields');
  const cashReceivedInput  = document.getElementById('cash-received');
  const finalizeBtn        = document.getElementById('finalize-sale');
  const emptyCartBtn       = document.getElementById('empty-cart');
  const genBtn             = document.getElementById('generate-invoice');
  const printBtn           = document.getElementById('print-invoice');
  let cart = [];

  // Fonction pour afficher des alertes colorées
  function showToast(message, type = 'info') {
    // Supprimer les anciennes alertes
    const existingAlert = document.querySelector('.stock-alert');
    if (existingAlert) existingAlert.remove();

    // Créer l’alerte colorée
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible stock-alert`;
    alertDiv.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      z-index: 1050;
      min-width: 300px;
      animation: slideIn 0.3s ease;
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    
    let icon = '';
    if (type === 'danger') icon = '<i class="fas fa-exclamation-triangle me-2"></i>';
    else if (type === 'success') icon = '<i class="fas fa-check-circle me-2"></i>';
    else if (type === 'warning') icon = '<i class="fas fa-exclamation-circle me-2"></i>';
    
    alertDiv.innerHTML = `
      ${icon}<strong>${message}</strong>
      <button type="button" class="btn-close" aria-label="Close"></button>
    `;

    document.body.appendChild(alertDiv);

    // Auto-fermeture après 4 secondes
    setTimeout(() => {
      alertDiv.style.animation = 'slideOut 0.3s ease';
      setTimeout(() => alertDiv.remove(), 300);
    }, 4000);

    // Fermeture manuelle
    alertDiv.querySelector('.btn-close').addEventListener('click', () => {
      alertDiv.style.animation = 'slideOut 0.3s ease';
      setTimeout(() => alertDiv.remove(), 300);
    });
  }

  // Fonction pour afficher une confirmation personnalisée compacte
  function showCustomConfirm(title, message, confirmText, cancelText, onConfirm) {
    const existingModal = document.querySelector('.custom-confirm-modal');
    if (existingModal) existingModal.remove();

    const modalHTML = `
      <div class="modal fade custom-confirm-modal" tabindex="-1" style="z-index: 1060;">
        <div class="modal-dialog modal-dialog-centered" style="max-width: 420px;">
          <div class="modal-content" style="border: none; border-radius: 10px; box-shadow: 0 6px 20px rgba(0,0,0,0.15);">
              <div class="modal-header text-white" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border: none; padding: 0.75rem 1rem;">
              <h6 class="modal-title mb-0" style="font-size: 1rem;">
                <i class="fas fa-trash-alt me-2"></i>${title}
              </h6>
              <button type="button" class="btn-close btn-close-white btn-sm" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body text-center" style="padding: 1.25rem 1rem;">
              <i class="fas fa-exclamation-circle text-warning" style="font-size: 2.2rem; margin-bottom: 0.5rem;"></i>
              <p class="mb-0" style="font-size: 0.95rem;"><strong>${message}</strong></p>
            </div>
            <div class="modal-footer justify-content-center" style="border: none; padding: 0.5rem 1rem 1rem; gap: 0.5rem;">
              <button type="button" class="btn btn-sm btn-secondary" data-bs-dismiss="modal" style="min-width: 85px; font-size: 0.875rem;">
                <i class="fas fa-times me-1"></i>${cancelText}
              </button>
              <button type="button" class="btn btn-sm btn-danger confirm-action" style="min-width: 85px; font-size: 0.875rem; background: linear-gradient(135deg, #f5576c 0%, #d63031 100%); border: none;">
                <i class="fas fa-trash me-1"></i>${confirmText}
              </button>
            </div>
          </div>
        </div>
      </div>
    `;

    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    const modal = document.querySelector('.custom-confirm-modal');
    const confirmBtn = modal.querySelector('.confirm-action');
    
    confirmBtn.addEventListener('click', function() {
      onConfirm();
      bootstrap.Modal.getInstance(modal).hide();
    });
    
    const bootstrapModal = new bootstrap.Modal(modal);
    bootstrapModal.show();
    
    modal.addEventListener('hidden.bs.modal', function() {
      modal.remove();
    });
  }


  // === NOUVELLE FONCTION POUR MISE À JOUR STOCK ===
  function updateStockDisplay(productId, newStock) {
    const stockIndicator = document.getElementById(`stock-${productId}`);
    const addButton = document.querySelector(`[data-sku="${productId}"]`);
    if (!stockIndicator || !addButton) return;

    let iconType, textClass;
    if (newStock > 10) {
      iconType = 'fa-boxes';
      textClass = 'text-success';
    } else if (newStock > 3) {
      iconType = 'fa-box';
      textClass = 'text-warning';
    } else if (newStock > 0) {
      iconType = 'fa-exclamation-triangle';
      textClass = 'text-danger';
    } else {
      iconType = 'fa-times-circle';
      textClass = 'text-secondary';
      addButton.disabled = true;
      addButton.innerHTML = '<i class="fas fa-times me-1"></i> Épuisé';
    }

    stockIndicator.innerHTML = `
      <i class="fas ${iconType} ${textClass} me-1"></i>
      <small class="${textClass} fw-bold">${newStock}</small>
    `;
    addButton.setAttribute('data-stock', newStock);
  }

  // Initialise états des boutons
  function initButtons() {
    finalizeBtn.disabled = true;
    finalizeBtn.classList.replace('btn-success', 'btn-secondary');
    finalizeBtn.innerHTML = '<i class="fas fa-check-circle"></i> Finaliser la vente';
    genBtn.disabled = true;
    genBtn.classList.replace('btn-outline-primary', 'btn-outline-secondary');
    printBtn.disabled = true;
    printBtn.classList.replace('btn-outline-primary', 'btn-outline-secondary');
  }
  initButtons();

  // Recherche de produits
  searchBtn.addEventListener('click', function(e) {
    e.preventDefault();
    const term = searchInput.value.trim();
    const url = new URL(window.location);
    if (term) url.searchParams.set('q', term);
    else url.searchParams.delete('q');
    url.searchParams.delete('page');
    window.location.href = url.toString();
  });
  searchInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
      e.preventDefault();
      searchBtn.click();
    }
  });

  // Ajouter au panier
  productList.addEventListener('click', function(e) {
    const btn = e.target.closest('.add-to-cart');
    if (!btn) return;
    const sku   = btn.dataset.sku;
    const name  = btn.dataset.name;
    const price = parseFloat(btn.dataset.price);
    const existing = cart.find(item => item.sku === sku);
    if (existing) existing.qty++;
    else cart.push({ sku, name, price, qty: 1 });
    renderCart();
  });

  emptyCartBtn.addEventListener('click', function() {
  if (cart.length === 0) {
    showToast('Le panier est déjà vide, aucun produit ajouté !', 'warning');
    return;
  }
  
  showCustomConfirm(
    'Vider le panier',
    'Voulez-vous vraiment vider entierement le panier ?',
    'Vider',
    'Annuler',
    function() {
      cart = [];
      renderCart();
      showToast('Panier vide avec succes !', 'success');
    }
  );
});





  // Mode de paiement
  paymentModeBtns.forEach(rb => {
    rb.addEventListener('change', function() {
      if (this.value === 'CASH') cashFields.style.display = '';
      else {
        cashFields.style.display = 'none';
        cashReceivedInput.value = '';
      }
    });
  });

  // Finaliser vente
  finalizeBtn.addEventListener('click', function() {
    if (cart.length === 0) {
      showToast('Le panier est vide.', 'danger');
      return;
    }
    const mode = document.querySelector('[name="payment_mode"]:checked').value;
    let cashReceived = 0;
    if (mode === 'CASH') {
      cashReceived = parseFloat(cashReceivedInput.value) || 0;
      if (cashReceived < calculateTotal()) {
        showToast('Montant en espèces insuffisant.', 'danger');
        return;
      }
    }
    const data = { items: cart, payment_mode: mode, cash_received: cashReceived };
    fetch('/core/caisse/checkout/', {
      method: 'POST',
      headers: {
        'X-CSRFToken': getCookie('csrftoken'),
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(data)
    })
    .then(resp => resp.json())
    .then(json => {
      if (!json.success) {
        showToast(json.error || 'Erreur lors de la finalisation.', 'danger');
        return;
      }
      finalizeBtn.disabled = true;
      finalizeBtn.classList.replace('btn-success', 'btn-secondary');
      finalizeBtn.innerHTML = '<i class="fas fa-check-circle"></i> Vente finalisée';
      finalizeBtn.dataset.saleId = json.sale_id;
      genBtn.disabled = false;
      genBtn.classList.replace('btn-outline-secondary', 'btn-primary');
      genBtn.setAttribute('data-enabled', 'true');
      printBtn.disabled = false;
      printBtn.classList.replace('btn-outline-secondary', 'btn-primary');
      printBtn.setAttribute('data-enabled', 'true');
      showToast('Vente finalisée avec succès !', 'success');

      // Mise à jour temps réel du stock
      if (json.updated_stocks) {
        Object.entries(json.updated_stocks).forEach(([productId, info]) => {
          updateStockDisplay(productId, info.new_stock);
        });
      }
    })
    .catch(err => {
      console.error(err);
      showToast('Erreur réseau. Veuillez réessayer.', 'danger');
    });
  });


  // Générer facture
  genBtn.addEventListener('click', function() {
    const saleId = finalizeBtn.dataset.saleId;
    if (!saleId) {
      showToast('Aucune vente sélectionnée.', 'danger');
      return;
    }
    fetch(`/core/caisse/sale-info/?sale_id=${saleId}`)
    .then(res => res.json())
    .then(data => {
      document.getElementById('modal-invoice-number').textContent = data.invoice_number;
      document.getElementById('modal-invoice-date').textContent    = data.date;
      document.getElementById('modal-invoice-cashier').textContent = data.cashier;
      document.getElementById('modal-invoice-customer').textContent= data.customer;
      document.getElementById('modal-invoice-total').textContent   = data.total_amount + ' €';
      const tbody = document.getElementById('modal-invoice-items');
      tbody.innerHTML = '';
      data.items.forEach(item => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td>${item.product}</td>
          <td class="text-center">${item.quantity}</td>
          <td class="text-end">${(item.line_total/item.quantity).toFixed(2)} €</td>
          <td class="text-end">${item.line_total} €</td>
        `;
        tbody.appendChild(tr);
      });
      const invoiceModal = new bootstrap.Modal(document.getElementById('invoiceModal'));
      invoiceModal.show();
      showToast('Facture générée avec succès !', 'success');
      setTimeout(() => invoiceModal.hide(), 5000);
    })
    .catch(err => {
      console.error(err);
      showToast('Erreur lors de la génération de la facture.', 'danger');
    });
  });

  // Imprimer facture
  printBtn.addEventListener('click', function() {
    const saleId = finalizeBtn.dataset.saleId;
    if (!saleId) {
      showToast('Aucune vente sélectionnée.', 'danger');
      return;
    }
    window.open(`/core/caisse/generate-invoice/?sale_id=${saleId}`, '_blank');
    genBtn.disabled = true;
    genBtn.classList.replace('btn-primary', 'btn-outline-secondary');
    printBtn.disabled = true;
    printBtn.classList.replace('btn-primary', 'btn-outline-secondary');
    finalizeBtn.disabled = false;
    finalizeBtn.classList.replace('btn-secondary', 'btn-success');
  });

  // Rendu panier
  function renderCart() {
    cartList.innerHTML = '';
    if (cart.length === 0) {
      cartList.innerHTML = '<li class="list-group-item text-center text-muted">Le panier est vide<br>Ajoutez des produits pour commencer</li>';
    } else {
      cart.forEach((item, idx) => {
        const li = document.createElement('li');
        li.className = 'list-group-item d-flex flex-column';
        li.innerHTML = `
          <div class="d-flex justify-content-between">
            <span class="product-name">${item.name}</span>
          </div>
          <div class="d-flex justify-content-end align-items-center mt-2">
            <button class="btn btn-sm btn-outline-secondary qty-btn mx-1" data-index="${idx}" data-action="decrease">−</button>
            <input type="number" min="1" class="form-control form-control-sm qty-input mx-1" style="width:60px;"
                   value="${item.qty}" data-index="${idx}">
            <button class="btn btn-sm btn-outline-secondary qty-btn mx-1" data-index="${idx}" data-action="increase">+</button>
            <button class="btn btn-sm btn-outline-danger remove-btn ms-3" data-index="${idx}">×</button>
          </div>`;
        cartList.appendChild(li);
      });
      document.querySelectorAll('.qty-btn').forEach(btn => {
        btn.addEventListener('click', e => {
          const idx = +btn.dataset.index;
          if (btn.dataset.action === 'increase') cart[idx].qty++;
          else if (cart[idx].qty > 1) cart[idx].qty--;
          renderCart();
        });
      });
      document.querySelectorAll('.qty-input').forEach(input => {
        input.addEventListener('change', e => {
          const idx = +e.target.dataset.index;
          cart[idx].qty = Math.max(1, parseInt(e.target.value) || 1);
          renderCart();
        });
      });
      document.querySelectorAll('.remove-btn').forEach(btn => {
        btn.addEventListener('click', e => {
          cart.splice(+btn.dataset.index, 1);
          renderCart();
        });
      });
    }
    cartCount.textContent = cart.reduce((sum, i) => sum + i.qty, 0);
    const subtotal = cart.reduce((sum, i) => sum + i.price * i.qty, 0);
    const tax      = subtotal * 0.2;
    const total    = subtotal + tax;
    subtotalEl.textContent = subtotal.toFixed(2) + ' €';
    taxEl.textContent      = tax.toFixed(2) + ' €';
    totalEl.textContent    = total.toFixed(2) + ' €';

    if (cart.length > 0) {
      finalizeBtn.disabled = false;
      finalizeBtn.classList.replace('btn-secondary', 'btn-success');
      finalizeBtn.innerHTML = '<i class="fas fa-check-circle"></i> Finaliser la vente';
    } else {
      initButtons();
    }
  }

  function calculateTotal() {
    const sub = parseFloat(subtotalEl.textContent) || 0;
    const tax = parseFloat(taxEl.textContent)    || 0;
    return sub + tax;
  }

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

  renderCart();
});
