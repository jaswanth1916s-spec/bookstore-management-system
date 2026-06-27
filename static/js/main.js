// Main JavaScript file for BookStore

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Add smooth scrolling to all in-page links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Navbar shadow on scroll
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        const onScroll = () => {
            if (window.scrollY > 10) {
                navbar.classList.add('navbar-scrolled');
            } else {
                navbar.classList.remove('navbar-scrolled');
            }
        };
        window.addEventListener('scroll', onScroll);
        onScroll();
    }

    // Add to cart micro-interaction (toast + cart badge bounce)
    const addToCartForms = document.querySelectorAll('.add-to-cart-form');
    addToCartForms.forEach(form => {
        form.addEventListener('submit', function () {
            const badge = document.querySelector('.cart-badge');
            if (badge) {
                badge.classList.remove('d-none');
                badge.classList.add('cart-badge-bounce');
                setTimeout(() => badge.classList.remove('cart-badge-bounce'), 600);
            }
            // If it's a standard form submission, the browser will reload anyway,
            // but this helps if we switch to AJAX cart later or for instant feedback.
            showToast('Added to cart', 'success');
        });
    });

    // Wishlist Heart Buttons AJAX trigger
    const wishlistBtns = document.querySelectorAll('.wishlist-heart-btn');
    wishlistBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            const productId = this.getAttribute('data-product-id');
            toggleWishlist(productId, this);
        });
    });
});

// Function to update cart count
function updateCartCount(count) {
    const cartBadge = document.querySelector('.cart-badge');
    if (cartBadge) {
        cartBadge.textContent = count;
        if (count > 0) {
            cartBadge.classList.remove('d-none');
        } else {
            cartBadge.classList.add('d-none');
        }
    }
}

// Function to show toast notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) return;

    // Map django/custom alert types to Bootstrap colors
    let bgClass = 'bg-primary';
    if (type === 'success') bgClass = 'bg-success';
    else if (type === 'danger' || type === 'error') bgClass = 'bg-danger';
    else if (type === 'warning') bgClass = 'bg-warning text-dark';
    else if (type === 'info') bgClass = 'bg-info text-dark';

    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white ${bgClass} border-0`;
    toast.role = 'alert';
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    // Adjust close button color based on text color
    const closeBtnClass = (type === 'warning' || type === 'info') ? '' : 'btn-close-white';
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body d-flex align-items-center">
                <i class="bi bi-info-circle-fill me-2"></i>
                ${message}
            </div>
            <button type="button" class="btn-close ${closeBtnClass} me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
    `;

    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast, {
        autohide: true,
        delay: 3500
    });
    
    bsToast.show();
    
    // Remove the toast after it's hidden
    toast.addEventListener('hidden.bs.toast', function () {
        toast.remove();
    });
}

// Function to toggle wishlist via AJAX
function toggleWishlist(productId, heartButton) {
    const url = `/wishlist/toggle/${productId}/`;
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;

    if (!csrfToken) {
        console.error('CSRF token not found. Cannot toggle wishlist.');
        showToast('Please sign in to add items to your wishlist.', 'warning');
        return;
    }

    fetch(url, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': csrfToken,
            'Content-Type': 'application/json'
        }
    })
    .then(response => {
        if (response.status === 403 || response.redirected) {
            // Redirect to login if user is unauthorized
            window.location.href = '/accounts/login/';
            return;
        }
        return response.json();
    })
    .then(data => {
        if (data && data.status === 'success') {
            const heartIcon = heartButton.querySelector('i');
            if (data.added) {
                heartButton.classList.add('active');
                if (heartIcon) {
                    heartIcon.className = 'bi bi-heart-fill';
                }
                showToast(data.message, 'success');
            } else {
                heartButton.classList.remove('active');
                if (heartIcon) {
                    heartIcon.className = 'bi bi-heart';
                }
                showToast(data.message, 'info');
                
                // If we are on the wishlist detail template page, animate-remove the item card
                const wishlistCard = heartButton.closest('.wishlist-item-card');
                if (wishlistCard) {
                    wishlistCard.style.opacity = '0';
                    wishlistCard.style.transform = 'scale(0.92)';
                    setTimeout(() => {
                        wishlistCard.remove();
                        // Check if wishlist page is now empty
                        const container = document.querySelector('.wishlist-items-container');
                        if (container && container.querySelectorAll('.wishlist-item-card').length === 0) {
                            container.innerHTML = `
                                <div class="col-12 text-center py-5">
                                    <div class="glass-panel p-5 text-center">
                                        <i class="bi bi-heartbreak display-1 text-muted mb-3"></i>
                                        <h3>Your wishlist is empty</h3>
                                        <p class="text-muted">Start exploring and save your favorite books!</p>
                                        <a href="/" class="btn btn-gradient-primary mt-3">Browse Books</a>
                                    </div>
                                </div>
                            `;
                        }
                    }, 400);
                }
            }
            
            // Update the wishlist counter badge
            updateWishlistCount(data.count);
        }
    })
    .catch(error => {
        console.error('Error toggling wishlist:', error);
        showToast('Something went wrong. Please check your connection.', 'danger');
    });
}

// Function to update wishlist count
function updateWishlistCount(count) {
    const badge = document.getElementById('wishlist-badge-count');
    if (badge) {
        badge.textContent = count;
        if (count > 0) {
            badge.classList.remove('d-none');
            badge.classList.add('wishlist-badge-bounce');
            setTimeout(() => badge.classList.remove('wishlist-badge-bounce'), 500);
        } else {
            badge.classList.add('d-none');
        }
    }
}
