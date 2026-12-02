### Architecture Specification: E-commerce Website

#### 1. Components
*   `Navbar`: Global header with cart badge & search trigger.
*   `ProductCatalog`: Grid wrapper for item cards.
*   `ProductCard`: Displays image, title, price, and "Add to Cart" CTA.
*   `SearchFilter`: Sidebar/top bar for category, price, and keyword filtering.
*   `CartDrawer`: Slide-over panel managing selected items and quantities.
*   `CheckoutModal`: Multi-step form for shipping and payment simulation.

#### 2. Routes
*   `/` - Home / Featured Products
*   `/products` - Full catalog with search/filter state (`?category=x&q=y`)
*   `/products/:id` - Single product detail view

#### 3. UI Screens
1.  **Catalog View**: Responsive grid with instant search and filter controls.
2.  **Product Detail Page**: High-res image, specs, quantity selector, and purchase buttons.
3.  **Checkout Modal**: Overlay containing address input, order summary, and success state.

#### 4. Test Plan
*   **Unit Tests**: Verify cart state updates (add, remove, quantity increment) and price calculations.
*   **Integration Tests**: Test filter inputs to ensure the product list updates correctly.
*   **E2E Tests**: Simulate user journey—search item, add to cart, open cart drawer, complete checkout modal, and verify success screen.