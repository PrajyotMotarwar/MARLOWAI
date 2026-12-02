# E-commerce Website Architecture Specification

## 1. Components
*   `Navbar`: Global navigation, cart badge counter.
*   `ProductGrid` / `ProductCard`: Displays catalog items, prices, and "Add to Cart" actions.
*   `SearchFilter`: Real-time query input and category/price filters.
*   `CartDrawer`: Slide-over cart managing items, quantities, and totals.
*   `CheckoutModal`: Multi-step form for shipping, payment, and order confirmation.

## 2. Routes
*   `GET /`: Landing page with featured products.
*   `GET /products`: Full product catalog with active search/filter state.
*   `GET /products/:id`: Detailed product view.

## 3. UI Screens
1.  **Catalog Screen**: Responsive grid with sticky sidebar filters and search bar.
2.  **Product Detail Screen**: Large imagery, description, stock status, and "Add to Cart" CTA.
3.  **Checkout Modal Screen**: Overlay containing shipping address inputs, payment method, and summary.

## 4. Test Plan
*   **Unit Tests**: Verify cart state reducer logic (add, remove, update quantity, total calculation).
*   **Integration Tests**: Test search filter query params updating the product grid in real-time.
*   **End-to-End (E2E) Test**: Simulate user journey—search item, add to cart, open checkout modal, submit order successfully.