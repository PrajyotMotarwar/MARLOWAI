# Architecture Specification: E-commerce Website

## 1. Components
- **CatalogGrid**: Renders product cards with image, title, price, and "Add to Cart" action.
- **SearchFilter**: Manages keyword search and category/price filters.
- **CartDrawer**: Slide-over panel for reviewing items, adjusting quantities, and subtotal calculation.
- **CheckoutModal**: Multi-step form for shipping details and payment simulation.

## 2. Routes
- `/`: Home page featuring featured products and promotional banners.
- `/products`: Full product catalog with active search and filter parameters.
- `/products/:id`: Detailed view of a single product with specs and quantity selector.

## 3. UI Screens
- **Catalog Screen**: Header with search bar, sidebar filters, and responsive product grid.
- **Product Details Screen**: Large imagery, description, and prominent "Add to Cart" CTA.
- **Checkout Screen (Modal)**: Clean overlay capturing shipping address, payment info, and order confirmation.

## 4. Test Plan
- **Unit Tests**: Verify cart state updates (add, remove, quantity change) and price calculations.
- **Integration Tests**: Test filter/search combinations against product data and ensure `CartDrawer` opens on add.
- **End-to-End (E2E) Tests**: Simulate user journey from searching a product, adding to cart, completing checkout, and viewing confirmation.