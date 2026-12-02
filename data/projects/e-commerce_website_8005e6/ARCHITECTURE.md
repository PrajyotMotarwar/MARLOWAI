# E-commerce Website Specification

## Tech Stack
- **Framework:** Next.js 14 (App Router)
- **Styling:** Tailwind CSS
- **State Management:** Zustand (Cart & Filters)
- **Icons:** Lucide React

## 1. Components
- **Navbar:** Logo, SearchBar, CartTrigger (with badge).
- **ProductGrid:** Responsive grid rendering `ProductCard` components.
- **ProductCard:** Image, Title, Price, and "Add to Cart" button.
- **FilterSidebar:** Category checkboxes, price range slider, and sort dropdown.
- **CartDrawer:** Slide-over panel showing item list, quantity toggles, and "Checkout" button.
- **CheckoutModal:** Form for shipping details and mock payment processing.

## 2. Routes
- `GET /`: Home page featuring the product catalog and search/filter interface.
- `GET /product/[id]`: Dynamic route for detailed product specifications and images.
- `GET /api/products`: Internal API route for fetching/filtering product data.

## 3. UI Screens
- **Catalog Screen:** The primary landing page. Features a sticky sidebar for filtering and a live-search bar that updates the product grid.
- **Detail Screen:** Focused view with high-resolution images, description, and "Related Products" section.
- **Checkout Flow:** A modal overlay triggered from the Cart. 
    - *Step 1:* Shipping info.
    - *Step 2:* Payment details.
    - *Step 3:* Order confirmation/Success state.

## 4. Test Plan
- **Unit Testing (Vitest):**
    - Validate currency formatting utility.
    - Ensure filter functions correctly group products by category.
- **Integration Testing (React Testing Library):**
    - Verify that clicking "Add to Cart" increments the Navbar badge.
    - Ensure the SearchBar filters the `ProductGrid` in real-time.
- **End-to-End (E2E) Testing (Playwright):**
    - **User Journey:** Search for "Shoes" -> Filter by "Size 10" -> Add to Cart -> Open Modal -> Complete Checkout -> View Success Message.
- **Performance:** Ensure Lighthouse score > 90 for mobile/desktop.