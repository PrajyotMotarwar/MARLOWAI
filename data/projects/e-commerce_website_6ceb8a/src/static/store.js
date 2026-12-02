// Client-Side Store and Cart Controller
const STORAGE_CART_KEY = "marlow_ecom_cart";

class StoreController {
    constructor() {
        this.cart = JSON.parse(localStorage.getItem(STORAGE_CART_KEY) || "[]");
        this.updateBadge();
    }

    saveCart() {
        localStorage.setItem(STORAGE_CART_KEY, JSON.stringify(this.cart));
        this.updateBadge();
    }

    addToCart(product) {
        const existing = this.cart.find(i => i.id === product.id);
        if (existing) {
            existing.qty += 1;
        } else {
            this.cart.push({ ...product, qty: 1 });
        }
        this.saveCart();
        alert(`Added "${product.name}" to cart!`);
    }

    removeFromCart(id) {
        this.cart = this.cart.filter(i => i.id !== id);
        this.saveCart();
        if (typeof renderCartTable === 'function') renderCartTable();
    }

    updateQty(id, delta) {
        const item = this.cart.find(i => i.id === id);
        if (item) {
            item.qty += delta;
            if (item.qty <= 0) {
                this.removeFromCart(id);
                return;
            }
        }
        this.saveCart();
        if (typeof renderCartTable === 'function') renderCartTable();
    }

    getCartTotal() {
        return this.cart.reduce((sum, item) => sum + (item.price * item.qty), 0);
    }

    updateBadge() {
        const badge = document.getElementById("cartCountBadge");
        if (badge) {
            const count = this.cart.reduce((s, i) => s + i.qty, 0);
            badge.innerText = count;
            badge.style.display = count > 0 ? "inline-block" : "none";
        }
    }
}

window.store = new StoreController();
