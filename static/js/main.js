// Simple cart using localStorage (front-end only demo)
document.addEventListener('DOMContentLoaded', function() {
    updateCartCount();
});

function getCart() {
    try {
        return JSON.parse(localStorage.getItem('smartmart_cart') || '[]');
    } catch (e) {
        return [];
    }
}

function saveCart(cart) {
    localStorage.setItem('smartmart_cart', JSON.stringify(cart));
    updateCartCount();
}

function addToCart(productId) {
    const cart = getCart();
    const item = cart.find(i => i.id === productId);
    if (item) {
        item.qty += 1;
    } else {
        cart.push({ id: productId, qty: 1 });
    }
    saveCart(cart);
    alert('Added to cart');
}

function updateCartCount() {
    const cart = getCart();
    const count = cart.reduce((s, i) => s + (i.qty || 0), 0);
    // Find or create a small cart badge in nav
    let badge = document.getElementById('cart-count-badge');
    if (!badge) {
        const nav = document.querySelector('.nav-links');
        if (nav) {
            const a = document.createElement('a');
            a.href = '#';
            a.id = 'cart-link';
            a.innerHTML = `Cart <span id="cart-count-badge">${count}</span>`;
            nav.insertBefore(a, nav.firstChild);
            return;
        }
        return;
    }
    badge.textContent = count;
}
