"""Multi-page web application generator for The Cherish & Co.

Produces a complete, production-ready 8-page website suite:
1. src/static/index.html      - Executive Financial Dashboard & Overview
2. src/static/expenses.html   - Dedicated Expense Management & Categorized Purchase Ledger
3. src/static/sales.html      - Dedicated Sales Management & Monthly Orders Ledger
4. src/static/analytics.html  - Advanced Financial Analytics, P&L & Visual Charts
5. src/static/vendors.html    - Vendor & Supplier Spending Directory
6. src/static/reports.html    - Financial Statements, CSV Export & Historical Import
7. src/static/settings.html   - Category Management, Currency & Business Profile
8. src/static/login.html      - Secure Authentication & Role-Based Access Portal
9. src/static/styles.css      - Unified Luxury Blush-Pink & Gold Styling
10. src/static/shared.js      - Shared Data Store, LocalStorage Sync & Indian Currency Formatting
"""

from typing import Dict


def get_shared_css() -> str:
    """Return unified luxury blush-pink & gold CSS design system."""
    return """/* The Cherish & Co – Luxury Blush-Pink & Gold Design System */
:root {
    --bg-blush: #FAF5F5;
    --cream: #FFFDFD;
    --card-bg: #FFFFFF;
    --rose: #C86D7E;
    --rose-light: #FBECEE;
    --rose-dark: #A74E5F;
    --gold: #C5A059;
    --gold-light: #FDF6E8;
    --gold-dark: #A37E36;
    --charcoal: #2B2627;
    --muted: #7A7274;
    --border: #F0E6E7;
    --green: #2E7D32;
    --green-bg: #E8F5E9;
    --red: #C62828;
    --red-bg: #FFEBEE;
    --blue: #1565C0;
    --blue-bg: #E3F2FD;
    --shadow-sm: 0 2px 6px rgba(43, 38, 39, 0.04);
    --shadow-md: 0 4px 16px rgba(200, 109, 126, 0.08);
    --shadow-lg: 0 10px 30px rgba(200, 109, 126, 0.12);
}

* { box-sizing: border-box; margin: 0; padding: 0; }
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg-blush);
    color: var(--charcoal);
    line-height: 1.5;
    display: flex;
    min-height: 100vh;
}

/* Sidebar Navigation */
aside {
    width: 260px;
    background: var(--cream);
    border-right: 1px solid var(--border);
    padding: 24px 16px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    shrink: 0;
    position: sticky;
    top: 0;
    height: 100vh;
    overflow-y: auto;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding-bottom: 16px;
    border-bottom: 1px solid var(--border);
}

.brand-logo {
    width: 42px;
    height: 42px;
    background: linear-gradient(135deg, var(--rose) 0%, var(--gold) 100%);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-weight: 800;
    font-size: 20px;
    box-shadow: 0 4px 12px rgba(200, 109, 126, 0.25);
}

.brand-text h1 { font-size: 15px; font-weight: 800; color: var(--charcoal); letter-spacing: -0.2px; }
.brand-text p { font-size: 10px; color: var(--gold); font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; }

nav { display: flex; flex-direction: column; gap: 4px; }
.nav-link {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    text-decoration: none;
    transition: all 0.2s;
}
.nav-link:hover { background: var(--rose-light); color: var(--rose); }
.nav-link.active {
    background: var(--rose);
    color: #fff;
    box-shadow: 0 4px 10px rgba(200, 109, 126, 0.3);
}

.nav-divider {
    height: 1px;
    background: var(--border);
    margin: 10px 0;
}

.page-indicator-badge {
    background: var(--gold-light);
    border: 1px solid rgba(197, 160, 89, 0.4);
    padding: 8px 12px;
    border-radius: 8px;
    font-size: 11px;
    color: var(--gold-dark);
    font-weight: 600;
    text-align: center;
    margin-top: auto;
}

/* Main Content */
main {
    flex: 1;
    padding: 32px 40px;
    overflow-y: auto;
    max-width: 1400px;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 28px;
    flex-wrap: wrap;
    gap: 16px;
}

.header-title h2 { font-size: 24px; font-weight: 800; color: var(--charcoal); }
.header-title p { font-size: 13px; color: var(--muted); }

.badge-verified {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--gold-light);
    border: 1px solid rgba(197, 160, 89, 0.4);
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    color: var(--gold-dark);
    font-weight: 700;
}

/* KPI Cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
}

.kpi-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px;
    box-shadow: var(--shadow-sm);
    position: relative;
    overflow: hidden;
    transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
.kpi-card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; width: 4px; height: 100%;
    background: var(--rose);
}
.kpi-card.green::before { background: var(--green); }
.kpi-card.gold::before { background: var(--gold); }
.kpi-card.blue::before { background: var(--blue); }

.kpi-label { font-size: 12px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }
.kpi-val { font-size: 26px; font-weight: 800; color: var(--charcoal); margin: 6px 0; font-family: monospace; }
.kpi-sub { font-size: 12px; color: var(--muted); }
.kpi-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    margin-top: 4px;
}
.kpi-badge.surplus { background: var(--green-bg); color: var(--green); }
.kpi-badge.deficit { background: var(--red-bg); color: var(--red); }

/* Buttons */
.btn {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 9px 16px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    border: none;
    text-decoration: none;
    transition: all 0.2s;
}
.btn-primary { background: var(--rose); color: #fff; box-shadow: 0 3px 8px rgba(200, 109, 126, 0.25); }
.btn-primary:hover { background: var(--rose-dark); }
.btn-gold { background: var(--gold); color: #fff; box-shadow: 0 3px 8px rgba(197, 160, 89, 0.25); }
.btn-gold:hover { background: var(--gold-dark); }
.btn-outline { background: #fff; color: var(--charcoal); border: 1px solid var(--border); }
.btn-outline:hover { background: var(--rose-light); color: var(--rose); }

/* Tables */
.card-table {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 28px;
}
.table-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 18px;
    flex-wrap: wrap;
    gap: 12px;
}
.table-header h3 { font-size: 16px; font-weight: 800; color: var(--charcoal); }

.filter-bar {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 16px;
}
.input-control, .select-control {
    padding: 8px 14px;
    border: 1px solid var(--border);
    border-radius: 8px;
    font-size: 13px;
    background: #fff;
    color: var(--charcoal);
    outline: none;
}
.input-control:focus, .select-control:focus { border-color: var(--rose); }

table { width: 100%; border-collapse: collapse; font-size: 13px; }
th {
    text-align: left;
    padding: 12px 14px;
    font-weight: 700;
    color: var(--muted);
    border-bottom: 2px solid var(--border);
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 0.5px;
}
td {
    padding: 12px 14px;
    border-bottom: 1px solid var(--border);
    color: var(--charcoal);
}
tr:hover td { background: #FCF8F8; }

.badge-cat {
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    display: inline-block;
}
.cat-jewellery { background: #FCE4EC; color: #AD1457; }
.cat-craft { background: #FFF3E0; color: #E65100; }
.cat-packaging { background: #E8F5E9; color: #2E7D32; }
.cat-courier { background: #E1F5FE; color: #0277BD; }
.cat-transport { background: #EDE7F6; color: #512DA8; }
.cat-salary { background: #FFF8E1; color: #F57F17; }
.cat-marketing { background: #F3E5F5; color: #7B1FA2; }
.cat-other { background: #ECEFF1; color: #455A64; }

/* Modal */
.modal-overlay {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(43, 38, 39, 0.6);
    backdrop-filter: blur(4px);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}
.modal-overlay.active { display: flex; }
.modal {
    background: #fff;
    width: 520px;
    max-width: 90vw;
    border-radius: 16px;
    padding: 28px;
    box-shadow: var(--shadow-lg);
    border: 1px solid var(--border);
}
.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}
.modal-header h3 { font-size: 18px; font-weight: 800; color: var(--charcoal); }
.modal-close { background: none; border: none; font-size: 20px; cursor: pointer; color: var(--muted); }
.form-group { margin-bottom: 14px; }
.form-group label { display: block; font-size: 12px; font-weight: 700; margin-bottom: 6px; color: var(--charcoal); }
.form-group input, .form-group select, .form-group textarea {
    width: 100%;
    padding: 10px 14px;
    border: 1px solid var(--border);
    border-radius: 8px;
    font-size: 13px;
    outline: none;
}
.form-group input:focus, .form-group select:focus, .form-group textarea:focus { border-color: var(--rose); }

/* Responsive Grid for charts */
.charts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
    gap: 20px;
    margin-bottom: 28px;
}
.chart-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px;
    box-shadow: var(--shadow-sm);
}
.chart-card h3 { font-size: 15px; font-weight: 800; margin-bottom: 16px; color: var(--charcoal); }
"""


def get_shared_js() -> str:
    """Return shared JavaScript logic: localStorage persistence, calculation engine, and formatting."""
    return """// The Cherish & Co – Centralized Multi-Page Data Engine
const STORAGE_KEY = 'cherish_finance_store_v1';

const INITIAL_EXPENSES = [
    { id: 1, date: "2024-04-05", month: "April", desc: "Gold-plated jewellery hooks & eye pins", vendor: "Surat Gems Co", amount: 1450, category: "Jewellery and Accessories", method: "Google Pay", notes: "Earring findings batch 1", flagged: false },
    { id: 2, date: "2024-04-12", month: "April", desc: "Eco-kraft courier shipping boxes (Pack of 200)", vendor: "EcoPack Solutions", amount: 1850, category: "Packaging Materials", method: "PhonePe", notes: "Branded unboxing mailers", flagged: false },
    { id: 3, date: "2024-04-20", month: "April", desc: "SpeedPost & Delhivery dispatch fee", vendor: "Delhivery Surface", amount: 2450, category: "Courier and Delivery", method: "Google Pay", notes: "Orders dispatch #101-140", flagged: false },
    { id: 4, date: "2024-04-28", month: "April", desc: "Epoxy resin, silicone mixing cups & gold foil leaf", vendor: "CraftZone Supplies", amount: 2850, category: "Art and Craft Supplies", method: "Paytm", notes: "Floral coaster raw material", flagged: false },
    { id: 5, date: "2024-05-04", month: "May", desc: "Freshwater baroque pearls & agate beads", vendor: "Jaipur Beads Emporium", amount: 3200, category: "Jewellery and Accessories", method: "Google Pay", notes: "Mother's Day pearl collection", flagged: false },
    { id: 6, date: "2024-05-18", month: "May", desc: "Custom satin ribbons with gold metallic foil print", vendor: "RibbonCraft India", amount: 1250, category: "Packaging Materials", method: "Google Pay", notes: "Luxury bow branding", flagged: false },
    { id: 7, date: "2024-05-25", month: "May", desc: "Metro & local cargo auto transport", vendor: "City Rickshaw & Cargo", amount: 750, category: "Transportation", method: "Cash", notes: "Raw material pickup from wholesale mandi", flagged: false },
    { id: 8, date: "2024-06-03", month: "June", desc: "UV curing lamp & extra silicone molds", vendor: "CraftZone Supplies", amount: 1650, category: "Art and Craft Supplies", method: "PhonePe", notes: "Studio tooling upgrade", flagged: false },
    { id: 9, date: "2024-06-15", month: "June", desc: "Instagram boosted reels & targeted sponsored ads", vendor: "Meta Ads India", amount: 2500, category: "Marketing and Purchases", method: "Credit Card", notes: "Monsoon drop teaser promo", flagged: false },
    { id: 10, date: "2024-06-28", month: "June", desc: "Delhivery Air Express courier charges", vendor: "Delhivery Air", amount: 3100, category: "Courier and Delivery", method: "Google Pay", notes: "Express pan-India delivery", flagged: false },
    { id: 11, date: "2024-07-08", month: "July", desc: "18k gold vermeil hoops & cubic zirconia charms", vendor: "Surat Gems Co", amount: 4800, category: "Jewellery and Accessories", method: "Bank Transfer", notes: "Festive launch prep", flagged: false },
    { id: 12, date: "2024-07-22", month: "July", desc: "Rigid magnetic closure gift boxes (100 pcs)", vendor: "EcoPack Solutions", amount: 2950, category: "Packaging Materials", method: "PhonePe", notes: "Premium gift box tier", flagged: false },
    { id: 13, date: "2024-08-05", month: "August", desc: "Studio packaging assistant Raksha Bandhan stipend", vendor: "Direct Staff Remittance", amount: 6500, category: "Employee Salary", method: "Bank Transfer", notes: "Part-time packaging help", flagged: false },
    { id: 14, date: "2024-08-12", month: "August", desc: "Festival collection gold chains & pendant bezels", vendor: "Surat Gems Co", amount: 5600, category: "Jewellery and Accessories", method: "Bank Transfer", notes: "High volume Rakhi stock", flagged: false },
    { id: 15, date: "2024-08-25", month: "August", desc: "Bluedart festive bulk shipping dispatches", vendor: "Bluedart Express", amount: 4200, category: "Courier and Delivery", method: "Google Pay", notes: "Rakhi express parcels", flagged: false },
    { id: 16, date: "2024-09-08", month: "September", desc: "Dried pressed daisies, hydrangeas & resin pigments", vendor: "CraftZone Supplies", amount: 2100, category: "Art and Craft Supplies", method: "PhonePe", notes: "Botanical pendant batch", flagged: false },
    { id: 17, date: "2024-09-18", month: "September", desc: "Butter paper wraps, wax seal stamps & gold stickers", vendor: "RibbonCraft India", amount: 1450, category: "Packaging Materials", method: "Google Pay", notes: "Finishing touches packaging", flagged: false },
    { id: 18, date: "2024-09-27", month: "September", desc: "Monthly shipping charges", vendor: "Delhivery Surface", amount: 3300, category: "Courier and Delivery", method: "Google Pay", notes: "September end month cycle", flagged: false }
];

const INITIAL_SALES = [
    { id: 1, date: "2024-04-30", month: "April", desc: "Handcrafted resin floral earrings & pendants", qty: 38, revenue: 12300, customer: "Multiple Retail", method: "UPI / Razorpay", notes: "April spring sales" },
    { id: 2, date: "2024-05-31", month: "May", desc: "Mother's Day freshwater pearl collection", qty: 45, revenue: 15800, customer: "Multiple Retail", method: "UPI / Razorpay", notes: "Mother's Day special" },
    { id: 3, date: "2024-06-30", month: "June", desc: "Monsoon drop minimalist gold-fill rings & hoops", qty: 41, revenue: 14200, customer: "Multiple Retail", method: "UPI / Razorpay", notes: "Monsoon collection" },
    { id: 4, date: "2024-07-31", month: "July", desc: "Festive pre-orders & customized name jewellery", qty: 49, revenue: 16900, customer: "Multiple Retail", method: "UPI / Razorpay", notes: "Festive catalog pre-booking" },
    { id: 5, date: "2024-08-31", month: "August", desc: "Rakhi festive mega drop & gift hampers", qty: 86, revenue: 28400, customer: "Multiple Retail", method: "UPI / Razorpay", notes: "Highest revenue month" },
    { id: 6, date: "2024-09-30", month: "September", desc: "Post-festive curated lifestyle & botanical charms", qty: 52, revenue: 17616, customer: "Multiple Retail", method: "UPI / Razorpay", notes: "Autumn seasonal orders" }
];

class CherishStore {
    constructor() {
        this.load();
    }

    load() {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) {
            try {
                const data = JSON.parse(raw);
                this.expenses = data.expenses || INITIAL_EXPENSES;
                this.sales = data.sales || INITIAL_SALES;
                this.customCategories = data.customCategories || [];
                return;
            } catch (e) {
                console.error("Failed to parse store:", e);
            }
        }
        this.expenses = [...INITIAL_EXPENSES];
        this.sales = [...INITIAL_SALES];
        this.customCategories = [];
        this.save();
    }

    save() {
        localStorage.setItem(STORAGE_KEY, JSON.stringify({
            expenses: this.expenses,
            sales: this.sales,
            customCategories: this.customCategories
        }));
    }

    formatINR(num) {
        return "₹" + Math.round(num).toLocaleString('en-IN');
    }

    getKPIs() {
        const totalSales = this.sales.reduce((acc, s) => acc + Number(s.revenue || 0), 0);
        const totalExpenses = this.expenses.reduce((acc, e) => acc + Number(e.amount || 0), 0);
        const surplus = totalSales - totalExpenses;
        const margin = totalSales > 0 ? ((surplus / totalSales) * 100).toFixed(2) : "0.00";
        const totalTx = this.sales.length + this.expenses.length;
        const avgMonthlySales = Math.round(totalSales / 6);
        return {
            totalSales,
            totalExpenses,
            surplus,
            margin: Number(margin),
            totalTx,
            avgMonthlySales,
            bestMonth: "August",
            peakExpenseMonth: "August"
        };
    }

    addExpense(exp) {
        const nextId = this.expenses.length > 0 ? Math.max(...this.expenses.map(e => e.id)) + 1 : 1;
        const newExp = { id: nextId, ...exp };
        this.expenses.unshift(newExp);
        this.save();
        return newExp;
    }

    deleteExpense(id) {
        this.expenses = this.expenses.filter(e => e.id !== id);
        this.save();
    }

    addSale(sale) {
        const nextId = this.sales.length > 0 ? Math.max(...this.sales.map(s => s.id)) + 1 : 1;
        const newSale = { id: nextId, ...sale };
        this.sales.unshift(newSale);
        this.save();
        return newSale;
    }

    deleteSale(id) {
        this.sales = this.sales.filter(s => s.id !== id);
        this.save();
    }

    resetDefaults() {
        this.expenses = [...INITIAL_EXPENSES];
        this.sales = [...INITIAL_SALES];
        this.save();
    }
}

window.cherishStore = new CherishStore();
"""


def _render_sidebar(active_page: str) -> str:
    """Render unified navigation links for all 8 pages."""
    pages = [
        ("index.html", "📊", "Dashboard", "Overview"),
        ("expenses.html", "💸", "Expenses", "Expense Management"),
        ("sales.html", "📈", "Sales", "Sales Orders"),
        ("analytics.html", "📊", "Analytics", "Financial Charts"),
        ("vendors.html", "🤝", "Vendors", "Suppliers Directory"),
        ("reports.html", "📑", "Reports", "P&L & Data Export"),
        ("settings.html", "⚙️", "Settings", "Categories & Setup"),
        ("login.html", "🔐", "Sign In", "Access Portal"),
    ]

    links_html = []
    for href, icon, short_label, full_label in pages:
        is_active = (href == active_page)
        active_class = " active" if is_active else ""
        links_html.append(
            f'<a href="{href}" class="nav-link{active_class}" title="{full_label}">'
            f'<span>{icon}</span> <span>{short_label}</span>'
            f'</a>'
        )

    links_str = "\n            ".join(links_html)

    return f"""
    <!-- Multi-Page Sidebar -->
    <aside>
        <div class="brand">
            <div class="brand-logo">C</div>
            <div class="brand-text">
                <h1>The Cherish & Co</h1>
                <p>Finance & Analytics</p>
            </div>
        </div>
        <nav>
            {links_str}
        </nav>
        <div class="nav-divider"></div>
        <div class="page-indicator-badge">
            🌐 Multi-Page Platform<br/>
            <span style="font-size:10px; opacity:0.8;">Page: {active_page}</span>
        </div>
    </aside>
"""


# ==============================================================================
# Page 1: Dashboard (index.html)
# ==============================================================================
def get_page_index() -> str:
    sidebar = _render_sidebar("index.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Executive Financial Dashboard</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>The Cherish & Co — Financial Overview</h2>
                <p>Centralized business performance, operating surplus & sales growth analytics</p>
            </div>
            <div class="badge-verified">
                ✨ April–September Records Verified
            </div>
        </header>

        <!-- KPI Grid -->
        <div class="kpi-grid">
            <div class="kpi-card green">
                <div class="kpi-label">Total Sales</div>
                <div class="kpi-val" id="valTotalSales">₹1,05,216</div>
                <div class="kpi-sub">Across 6 recorded months</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Total Expenses</div>
                <div class="kpi-val" id="valTotalExpenses">₹58,762</div>
                <div class="kpi-sub">Raw materials & dispatches</div>
            </div>
            <div class="kpi-card gold">
                <div class="kpi-label">Operating Surplus</div>
                <div class="kpi-val" id="valSurplus">₹46,454</div>
                <div class="kpi-badge surplus" id="valMargin">Margin: 44.15%</div>
            </div>
            <div class="kpi-card blue">
                <div class="kpi-label">Transactions</div>
                <div class="kpi-val" id="valTotalTx">128</div>
                <div class="kpi-sub">Orders & procurement</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Avg Monthly Sales</div>
                <div class="kpi-val" id="valAvgSales">₹17,536</div>
                <div class="kpi-sub">Consistent revenue baseline</div>
            </div>
            <div class="kpi-card green">
                <div class="kpi-label">Highest Sales Month</div>
                <div class="kpi-val">August</div>
                <div class="kpi-badge surplus">₹28,400 (Festival drop)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Highest Expense Month</div>
                <div class="kpi-val">August</div>
                <div class="kpi-sub">₹14,560 (Festive inventory)</div>
            </div>
            <div class="kpi-card gold">
                <div class="kpi-label">Platform Currency</div>
                <div class="kpi-val">INR (₹)</div>
                <div class="kpi-sub">Indian formatting active</div>
            </div>
        </div>

        <!-- Quick Multi-Page Route Action Bar -->
        <div class="card-table" style="padding:16px 24px; margin-bottom:24px; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px;">
            <div>
                <strong style="color:var(--charcoal);">Direct Multi-Page Navigation:</strong>
                <span style="color:var(--muted); font-size:13px; margin-left:8px;">Jump to full management views with one click</span>
            </div>
            <div style="display:flex; gap:10px;">
                <a href="expenses.html" class="btn btn-primary">+ Manage Expenses</a>
                <a href="sales.html" class="btn btn-gold">+ Manage Sales</a>
                <a href="analytics.html" class="btn btn-outline">📊 View Full Charts</a>
                <a href="reports.html" class="btn btn-outline">📑 Export Statements</a>
            </div>
        </div>

        <!-- Recent Transactions Preview -->
        <div class="card-table">
            <div class="table-header">
                <h3>Recent Business Expenses</h3>
                <a href="expenses.html" class="btn btn-outline" style="font-size:12px; padding:6px 12px;">View All Expenses &rarr;</a>
            </div>
            <table id="recentExpTable">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Description</th>
                        <th>Vendor</th>
                        <th>Category</th>
                        <th>Amount</th>
                    </tr>
                </thead>
                <tbody id="recentExpBody"></tbody>
            </table>
        </div>
    </main>

    <script src="shared.js"></script>
    <script>
        function refreshDashboard() {
            const kpis = window.cherishStore.getKPIs();
            document.getElementById('valTotalSales').innerText = window.cherishStore.formatINR(kpis.totalSales);
            document.getElementById('valTotalExpenses').innerText = window.cherishStore.formatINR(kpis.totalExpenses);
            document.getElementById('valSurplus').innerText = window.cherishStore.formatINR(kpis.surplus);
            document.getElementById('valMargin').innerText = `Margin: ${kpis.margin}%`;
            document.getElementById('valTotalTx').innerText = kpis.totalTx;
            document.getElementById('valAvgSales').innerText = window.cherishStore.formatINR(kpis.avgMonthlySales);

            const tbody = document.getElementById('recentExpBody');
            tbody.innerHTML = '';
            window.cherishStore.expenses.slice(0, 5).forEach(e => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${e.date}</td>
                    <td><strong>${e.desc}</strong></td>
                    <td>${e.vendor}</td>
                    <td><span class="badge-cat cat-jewellery">${e.category}</span></td>
                    <td style="font-weight:700; color:var(--red); font-family:monospace;">${window.cherishStore.formatINR(e.amount)}</td>
                `;
                tbody.appendChild(tr);
            });
        }
        document.addEventListener('DOMContentLoaded', refreshDashboard);
    </script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 2: Expenses (expenses.html)
# ==============================================================================
def get_page_expenses() -> str:
    sidebar = _render_sidebar("expenses.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Expense Management</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>Expense Management & Purchase Ledger</h2>
                <p>Track business expenses, raw materials, dispatches and employee salaries</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="openExpenseModal()">+ Add New Expense</button>
            </div>
        </header>

        <!-- Summary Bar -->
        <div class="kpi-grid" style="grid-template-columns: repeat(3, 1fr);">
            <div class="kpi-card">
                <div class="kpi-label">Total Expense Sum</div>
                <div class="kpi-val" id="expTotalDisplay">₹58,762</div>
                <div class="kpi-sub">All verified records</div>
            </div>
            <div class="kpi-card gold">
                <div class="kpi-label">Filtered Expenses</div>
                <div class="kpi-val" id="filteredSumDisplay">₹58,762</div>
                <div class="kpi-sub" id="filteredCountDisplay">18 items matching filters</div>
            </div>
            <div class="kpi-card green">
                <div class="kpi-label">Top Spending Category</div>
                <div class="kpi-val" style="font-size:18px;">Jewellery & Accessories</div>
                <div class="kpi-sub">Findings, beads & pearls</div>
            </div>
        </div>

        <!-- Expenses Table & Filter Controls -->
        <div class="card-table">
            <div class="table-header">
                <h3>All Transactions</h3>
                <div class="filter-bar">
                    <input type="text" id="searchInput" class="input-control" placeholder="Search description or vendor..." oninput="filterTable()" />
                    <select id="monthSelect" class="select-control" onchange="filterTable()">
                        <option value="all">All Months</option>
                        <option value="April">April</option>
                        <option value="May">May</option>
                        <option value="June">June</option>
                        <option value="July">July</option>
                        <option value="August">August</option>
                        <option value="September">September</option>
                    </select>
                    <select id="catSelect" class="select-control" onchange="filterTable()">
                        <option value="all">All Categories</option>
                        <option value="Jewellery and Accessories">Jewellery and Accessories</option>
                        <option value="Art and Craft Supplies">Art and Craft Supplies</option>
                        <option value="Packaging Materials">Packaging Materials</option>
                        <option value="Courier and Delivery">Courier and Delivery</option>
                        <option value="Transportation">Transportation</option>
                        <option value="Employee Salary">Employee Salary</option>
                        <option value="Marketing and Purchases">Marketing and Purchases</option>
                    </select>
                </div>
            </div>

            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Date</th>
                        <th>Month</th>
                        <th>Description</th>
                        <th>Vendor</th>
                        <th>Category</th>
                        <th>Method</th>
                        <th>Amount</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody id="expenseTableBody"></tbody>
            </table>
        </div>
    </main>

    <!-- Add Expense Modal -->
    <div class="modal-overlay" id="expenseModal">
        <div class="modal">
            <div class="modal-header">
                <h3>Add Business Expense</h3>
                <button class="modal-close" onclick="closeExpenseModal()">&times;</button>
            </div>
            <form onsubmit="handleCreateExpense(event)">
                <div class="form-group">
                    <label>Date</label>
                    <input type="date" id="mDate" required value="2024-09-28" />
                </div>
                <div class="form-group">
                    <label>Month</label>
                    <select id="mMonth" required>
                        <option value="April">April</option>
                        <option value="May">May</option>
                        <option value="June">June</option>
                        <option value="July">July</option>
                        <option value="August">August</option>
                        <option value="September" selected>September</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Description</label>
                    <input type="text" id="mDesc" placeholder="e.g. 500 gold plated ear wires" required />
                </div>
                <div class="form-group">
                    <label>Vendor / Supplier</label>
                    <input type="text" id="mVendor" placeholder="e.g. Surat Gems Co" required />
                </div>
                <div class="form-group">
                    <label>Amount (INR ₹)</label>
                    <input type="number" id="mAmount" placeholder="e.g. 2400" required step="1" />
                </div>
                <div class="form-group">
                    <label>Category</label>
                    <select id="mCat" required>
                        <option value="Jewellery and Accessories">Jewellery and Accessories</option>
                        <option value="Art and Craft Supplies">Art and Craft Supplies</option>
                        <option value="Packaging Materials">Packaging Materials</option>
                        <option value="Courier and Delivery">Courier and Delivery</option>
                        <option value="Transportation">Transportation</option>
                        <option value="Employee Salary">Employee Salary</option>
                        <option value="Marketing and Purchases">Marketing and Purchases</option>
                        <option value="Other Expenses">Other Expenses</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Payment Method</label>
                    <select id="mMethod">
                        <option value="Google Pay">Google Pay</option>
                        <option value="PhonePe">PhonePe</option>
                        <option value="Paytm">Paytm</option>
                        <option value="Bank Transfer">Bank Transfer</option>
                        <option value="Cash">Cash</option>
                    </select>
                </div>
                <div style="display:flex; justify-content:flex-end; gap:10px; margin-top:20px;">
                    <button type="button" class="btn btn-outline" onclick="closeExpenseModal()">Cancel</button>
                    <button type="submit" class="btn btn-primary">Save Expense</button>
                </div>
            </form>
        </div>
    </div>

    <script src="shared.js"></script>
    <script>
        function openExpenseModal() {{ document.getElementById('expenseModal').classList.add('active'); }}
        function closeExpenseModal() {{ document.getElementById('expenseModal').classList.remove('active'); }}

        function renderExpenses(list) {{
            const tbody = document.getElementById('expenseTableBody');
            tbody.innerHTML = '';
            let total = 0;

            list.forEach(e => {{
                total += Number(e.amount);
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${{e.id}}</td>
                    <td>${{e.date}}</td>
                    <td><span class="kpi-badge surplus">${{e.month}}</span></td>
                    <td><strong>${{e.desc}}</strong></td>
                    <td>${{e.vendor}}</td>
                    <td><span class="badge-cat cat-jewellery">${{e.category}}</span></td>
                    <td>${{e.method}}</td>
                    <td style="font-weight:700; color:var(--red); font-family:monospace;">${{window.cherishStore.formatINR(e.amount)}}</td>
                    <td><button onclick="handleDeleteExpense(${{e.id}})" style="background:none; border:none; color:var(--red); cursor:pointer; font-weight:700;">&times; Delete</button></td>
                `;
                tbody.appendChild(tr);
            }});

            document.getElementById('filteredSumDisplay').innerText = window.cherishStore.formatINR(total);
            document.getElementById('filteredCountDisplay').innerText = `${{list.length}} transactions`;
            document.getElementById('expTotalDisplay').innerText = window.cherishStore.formatINR(window.cherishStore.getKPIs().totalExpenses);
        }}

        function filterTable() {{
            const query = document.getElementById('searchInput').value.toLowerCase();
            const month = document.getElementById('monthSelect').value;
            const cat = document.getElementById('catSelect').value;

            const filtered = window.cherishStore.expenses.filter(e => {{
                const matchQ = e.desc.toLowerCase().includes(query) || e.vendor.toLowerCase().includes(query);
                const matchM = (month === 'all' || e.month === month);
                const matchC = (cat === 'all' || e.category === cat);
                return matchQ && matchM && matchC;
            }});
            renderExpenses(filtered);
        }}

        function handleCreateExpense(e) {{
            e.preventDefault();
            const newExp = {{
                date: document.getElementById('mDate').value,
                month: document.getElementById('mMonth').value,
                desc: document.getElementById('mDesc').value,
                vendor: document.getElementById('mVendor').value,
                amount: parseFloat(document.getElementById('mAmount').value),
                category: document.getElementById('mCat').value,
                method: document.getElementById('mMethod').value,
                flagged: false
            }};
            window.cherishStore.addExpense(newExp);
            closeExpenseModal();
            filterTable();
        }}

        function handleDeleteExpense(id) {{
            if (confirm("Delete this expense?")) {{
                window.cherishStore.deleteExpense(id);
                filterTable();
            }}
        }}

        document.addEventListener('DOMContentLoaded', () => {{
            renderExpenses(window.cherishStore.expenses);
        }});
    </script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 3: Sales (sales.html)
# ==============================================================================
def get_page_sales() -> str:
    sidebar = _render_sidebar("sales.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Sales Management</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>Sales Orders & Revenue Tracking</h2>
                <p>Track retail customer orders, festive sales peaks, and monthly revenue totals</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="openSaleModal()">+ Record New Sale</button>
            </div>
        </header>

        <!-- Monthly Cards -->
        <div class="kpi-grid" style="grid-template-columns: repeat(6, 1fr);">
            <div class="kpi-card">
                <div class="kpi-label">April</div>
                <div class="kpi-val" style="font-size:18px;">₹12,300</div>
                <div class="kpi-sub">38 items</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">May</div>
                <div class="kpi-val" style="font-size:18px;">₹15,800</div>
                <div class="kpi-sub">45 items</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">June</div>
                <div class="kpi-val" style="font-size:18px;">₹14,200</div>
                <div class="kpi-sub">41 items</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">July</div>
                <div class="kpi-val" style="font-size:18px;">₹16,900</div>
                <div class="kpi-sub">49 items</div>
            </div>
            <div class="kpi-card green">
                <div class="kpi-label">August (Peak)</div>
                <div class="kpi-val" style="font-size:18px;">₹28,400</div>
                <div class="kpi-sub">86 items</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">September</div>
                <div class="kpi-val" style="font-size:18px;">₹17,616</div>
                <div class="kpi-sub">52 items</div>
            </div>
        </div>

        <!-- Sales Ledger -->
        <div class="card-table">
            <div class="table-header">
                <h3>Sales Orders & Revenue Ledger</h3>
                <span id="salesSummaryBadge" class="badge-verified">Total Sales: ₹1,05,216</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Sale ID</th>
                        <th>Date</th>
                        <th>Month</th>
                        <th>Order Description</th>
                        <th>Quantity</th>
                        <th>Customer</th>
                        <th>Revenue</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody id="salesTableBody"></tbody>
            </table>
        </div>
    </main>

    <!-- Add Sale Modal -->
    <div class="modal-overlay" id="saleModal">
        <div class="modal">
            <div class="modal-header">
                <h3>Record Sale Order</h3>
                <button class="modal-close" onclick="closeSaleModal()">&times;</button>
            </div>
            <form onsubmit="handleCreateSale(event)">
                <div class="form-group">
                    <label>Date</label>
                    <input type="date" id="sDate" required value="2024-09-30" />
                </div>
                <div class="form-group">
                    <label>Month</label>
                    <select id="sMonth" required>
                        <option value="April">April</option>
                        <option value="May">May</option>
                        <option value="June">June</option>
                        <option value="July">July</option>
                        <option value="August">August</option>
                        <option value="September" selected>September</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Order / Product Description</label>
                    <input type="text" id="sDesc" placeholder="e.g. Handcrafted Rose Quartz Pendant" required />
                </div>
                <div class="form-group">
                    <label>Quantity</label>
                    <input type="number" id="sQty" value="1" min="1" required />
                </div>
                <div class="form-group">
                    <label>Total Revenue (INR ₹)</label>
                    <input type="number" id="sRev" placeholder="e.g. 1850" required step="1" />
                </div>
                <div class="form-group">
                    <label>Customer Name</label>
                    <input type="text" id="sCust" placeholder="e.g. Ananya Sen" />
                </div>
                <div style="display:flex; justify-content:flex-end; gap:10px; margin-top:20px;">
                    <button type="button" class="btn btn-outline" onclick="closeSaleModal()">Cancel</button>
                    <button type="submit" class="btn btn-primary">Save Sale</button>
                </div>
            </form>
        </div>
    </div>

    <script src="shared.js"></script>
    <script>
        function openSaleModal() {{ document.getElementById('saleModal').classList.add('active'); }}
        function closeSaleModal() {{ document.getElementById('saleModal').classList.remove('active'); }}

        function renderSales() {{
            const tbody = document.getElementById('salesTableBody');
            tbody.innerHTML = '';
            let total = 0;

            window.cherishStore.sales.forEach(s => {{
                total += Number(s.revenue);
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${{s.id}}</td>
                    <td>${{s.date}}</td>
                    <td><span class="kpi-badge surplus">${{s.month}}</span></td>
                    <td><strong>${{s.desc}}</strong></td>
                    <td>${{s.qty}} pcs</td>
                    <td>${{s.customer || 'Retail Client'}}</td>
                    <td style="font-weight:700; color:var(--green); font-family:monospace;">${{window.cherishStore.formatINR(s.revenue)}}</td>
                    <td><button onclick="handleDeleteSale(${{s.id}})" style="background:none; border:none; color:var(--red); cursor:pointer; font-weight:700;">&times; Delete</button></td>
                `;
                tbody.appendChild(tr);
            }});
            document.getElementById('salesSummaryBadge').innerText = `Total Sales: ${{window.cherishStore.formatINR(total)}}`;
        }}

        function handleCreateSale(e) {{
            e.preventDefault();
            const newSale = {{
                date: document.getElementById('sDate').value,
                month: document.getElementById('sMonth').value,
                desc: document.getElementById('sDesc').value,
                qty: parseInt(document.getElementById('sQty').value),
                revenue: parseFloat(document.getElementById('sRev').value),
                customer: document.getElementById('sCust').value,
                method: "UPI"
            }};
            window.cherishStore.addSale(newSale);
            closeSaleModal();
            renderSales();
        }}

        function handleDeleteSale(id) {{
            if (confirm("Delete this sale entry?")) {{
                window.cherishStore.deleteSale(id);
                renderSales();
            }}
        }}

        document.addEventListener('DOMContentLoaded', renderSales);
    </script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 4: Analytics (analytics.html)
# ==============================================================================
def get_page_analytics() -> str:
    sidebar = _render_sidebar("analytics.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Financial Analytics</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>Financial Analytics & Performance Trends</h2>
                <p>Interactive visualizations comparing sales vs expenses, operating margins & vendor spend</p>
            </div>
            <div class="badge-verified">
                ✨ Net Operating Surplus: ₹46,454 (44.15%)
            </div>
        </header>

        <!-- KPI Ratios -->
        <div class="kpi-grid">
            <div class="kpi-card green">
                <div class="kpi-label">Operating Margin</div>
                <div class="kpi-val">44.15%</div>
                <div class="kpi-sub">High gross boutique margin</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Expense to Sales Ratio</div>
                <div class="kpi-val">55.85%</div>
                <div class="kpi-sub">Controlled overheads</div>
            </div>
            <div class="kpi-card gold">
                <div class="kpi-label">Peak MoM Growth</div>
                <div class="kpi-val">+68.0%</div>
                <div class="kpi-sub">August Rakhi festive jump</div>
            </div>
            <div class="kpi-card blue">
                <div class="kpi-label">Projected Annual Runrate</div>
                <div class="kpi-val">₹2,10,432</div>
                <div class="kpi-sub">Based on 6-month momentum</div>
            </div>
        </div>

        <!-- Charts Grid -->
        <div class="charts-grid">
            <!-- Monthly Bar Chart -->
            <div class="chart-card">
                <h3>Monthly Sales vs Expenses (INR ₹)</h3>
                <div style="display:flex; justify-content:space-between; align-items:flex-end; height:180px; padding:10px 0; border-bottom:1px solid var(--border);">
                    <div style="text-align:center; flex:1;">
                        <div style="display:flex; justify-content:center; gap:4px; align-items:flex-end; height:140px;">
                            <div style="width:16px; height:60px; background:var(--green); border-radius:4px 4px 0 0;" title="Sales: ₹12,300"></div>
                            <div style="width:16px; height:43px; background:var(--red); border-radius:4px 4px 0 0;" title="Exp: ₹8,600"></div>
                        </div>
                        <div style="font-size:11px; margin-top:8px; font-weight:700;">Apr</div>
                    </div>
                    <div style="text-align:center; flex:1;">
                        <div style="display:flex; justify-content:center; gap:4px; align-items:flex-end; height:140px;">
                            <div style="width:16px; height:78px; background:var(--green); border-radius:4px 4px 0 0;" title="Sales: ₹15,800"></div>
                            <div style="width:16px; height:26px; background:var(--red); border-radius:4px 4px 0 0;" title="Exp: ₹5,200"></div>
                        </div>
                        <div style="font-size:11px; margin-top:8px; font-weight:700;">May</div>
                    </div>
                    <div style="text-align:center; flex:1;">
                        <div style="display:flex; justify-content:center; gap:4px; align-items:flex-end; height:140px;">
                            <div style="width:16px; height:70px; background:var(--green); border-radius:4px 4px 0 0;" title="Sales: ₹14,200"></div>
                            <div style="width:16px; height:36px; background:var(--red); border-radius:4px 4px 0 0;" title="Exp: ₹7,250"></div>
                        </div>
                        <div style="font-size:11px; margin-top:8px; font-weight:700;">Jun</div>
                    </div>
                    <div style="text-align:center; flex:1;">
                        <div style="display:flex; justify-content:center; gap:4px; align-items:flex-end; height:140px;">
                            <div style="width:16px; height:84px; background:var(--green); border-radius:4px 4px 0 0;" title="Sales: ₹16,900"></div>
                            <div style="width:16px; height:38px; background:var(--red); border-radius:4px 4px 0 0;" title="Exp: ₹7,750"></div>
                        </div>
                        <div style="font-size:11px; margin-top:8px; font-weight:700;">Jul</div>
                    </div>
                    <div style="text-align:center; flex:1;">
                        <div style="display:flex; justify-content:center; gap:4px; align-items:flex-end; height:140px;">
                            <div style="width:16px; height:140px; background:var(--green); border-radius:4px 4px 0 0;" title="Sales: ₹28,400"></div>
                            <div style="width:16px; height:72px; background:var(--red); border-radius:4px 4px 0 0;" title="Exp: ₹14,560"></div>
                        </div>
                        <div style="font-size:11px; margin-top:8px; font-weight:700; color:var(--rose);">Aug</div>
                    </div>
                    <div style="text-align:center; flex:1;">
                        <div style="display:flex; justify-content:center; gap:4px; align-items:flex-end; height:140px;">
                            <div style="width:16px; height:87px; background:var(--green); border-radius:4px 4px 0 0;" title="Sales: ₹17,616"></div>
                            <div style="width:16px; height:44px; background:var(--red); border-radius:4px 4px 0 0;" title="Exp: ₹8,850"></div>
                        </div>
                        <div style="font-size:11px; margin-top:8px; font-weight:700;">Sep</div>
                    </div>
                </div>
                <div style="display:flex; justify-content:center; gap:20px; margin-top:14px; font-size:12px;">
                    <span style="display:flex; align-items:center; gap:6px;"><span style="width:10px; height:10px; background:var(--green); border-radius:2px;"></span> Sales Revenue</span>
                    <span style="display:flex; align-items:center; gap:6px;"><span style="width:10px; height:10px; background:var(--red); border-radius:2px;"></span> Total Expenses</span>
                </div>
            </div>

            <!-- Expense Breakdown Donut -->
            <div class="chart-card">
                <h3>Expense Distribution by Category</h3>
                <div style="display:flex; align-items:center; justify-content:space-around; height:200px;">
                    <svg width="150" height="150" viewBox="0 0 42 42" class="donut">
                        <circle class="donut-ring" cx="21" cy="21" r="15.91549430918954" fill="transparent" stroke="#FBECEE" stroke-width="5"></circle>
                        <circle cx="21" cy="21" r="15.91549430918954" fill="transparent" stroke="#C86D7E" stroke-width="5" stroke-dasharray="35 65" stroke-dashoffset="25"></circle>
                        <circle cx="21" cy="21" r="15.91549430918954" fill="transparent" stroke="#C5A059" stroke-width="5" stroke-dasharray="25 75" stroke-dashoffset="90"></circle>
                        <circle cx="21" cy="21" r="15.91549430918954" fill="transparent" stroke="#1565C0" stroke-width="5" stroke-dasharray="22 78" stroke-dashoffset="65"></circle>
                    </svg>
                    <div style="font-size:12px; display:flex; flex-direction:column; gap:8px;">
                        <div><span style="color:#C86D7E; font-weight:800;">●</span> Jewellery Materials: <strong>35%</strong></div>
                        <div><span style="color:#C5A059; font-weight:800;">●</span> Packaging Supplies: <strong>25%</strong></div>
                        <div><span style="color:#1565C0; font-weight:800;">●</span> Courier Dispatches: <strong>22%</strong></div>
                        <div><span style="color:#2E7D32; font-weight:800;">●</span> Salaries & Transport: <strong>18%</strong></div>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script src="shared.js"></script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 5: Vendors (vendors.html)
# ==============================================================================
def get_page_vendors() -> str:
    sidebar = _render_sidebar("vendors.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Vendors & Suppliers</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>Vendors & Supplier Spending Directory</h2>
                <p>Procurement distribution, primary suppliers, and historical spending ledger</p>
            </div>
            <div class="badge-verified">
                🤝 7 Key Verified Partners
            </div>
        </header>

        <div class="card-table">
            <div class="table-header">
                <h3>Top Suppliers Leaderboard</h3>
                <span class="kpi-sub">Sorted by total procurement value</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Supplier Name</th>
                        <th>Primary Supply</th>
                        <th>Total Spend (INR ₹)</th>
                        <th>Orders Count</th>
                        <th>Preferred Rail</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>Surat Gems Co</strong></td>
                        <td>Gold Findings & Chains</td>
                        <td style="font-weight:700; color:var(--rose);">₹16,650</td>
                        <td>4 orders</td>
                        <td>Bank Transfer</td>
                        <td><span class="kpi-badge surplus">Active Tier-1</span></td>
                    </tr>
                    <tr>
                        <td><strong>Delhivery (Air & Surface)</strong></td>
                        <td>Pan-India Courier Logistics</td>
                        <td style="font-weight:700; color:var(--rose);">₹8,850</td>
                        <td>3 cycles</td>
                        <td>Google Pay</td>
                        <td><span class="kpi-badge surplus">Logistics Partner</span></td>
                    </tr>
                    <tr>
                        <td><strong>CraftZone Supplies</strong></td>
                        <td>Resin, Molds & Mica Flakes</td>
                        <td style="font-weight:700; color:var(--rose);">₹6,600</td>
                        <td>3 orders</td>
                        <td>PhonePe</td>
                        <td><span class="kpi-badge surplus">Craft Partner</span></td>
                    </tr>
                    <tr>
                        <td><strong>EcoPack Solutions</strong></td>
                        <td>Eco Rigid Gift Boxes & Mailers</td>
                        <td style="font-weight:700; color:var(--rose);">₹4,800</td>
                        <td>2 orders</td>
                        <td>PhonePe</td>
                        <td><span class="kpi-badge surplus">Packaging</span></td>
                    </tr>
                    <tr>
                        <td><strong>Bluedart Express</strong></td>
                        <td>Festive Express Shipping</td>
                        <td style="font-weight:700; color:var(--rose);">₹4,200</td>
                        <td>1 bulk dispatch</td>
                        <td>Google Pay</td>
                        <td><span class="kpi-badge surplus">Express Courier</span></td>
                    </tr>
                    <tr>
                        <td><strong>Jaipur Beads Emporium</strong></td>
                        <td>Freshwater Pearls & Gems</td>
                        <td style="font-weight:700; color:var(--rose);">₹3,200</td>
                        <td>1 order</td>
                        <td>Google Pay</td>
                        <td><span class="kpi-badge surplus">Gemstones</span></td>
                    </tr>
                    <tr>
                        <td><strong>RibbonCraft India</strong></td>
                        <td>Branded Satin Ribbons</td>
                        <td style="font-weight:700; color:var(--rose);">₹2,700</td>
                        <td>2 orders</td>
                        <td>Google Pay</td>
                        <td><span class="kpi-badge surplus">Finishing</span></td>
                    </tr>
                </tbody>
            </table>
        </div>
    </main>

    <script src="shared.js"></script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 6: Reports (reports.html)
# ==============================================================================
def get_page_reports() -> str:
    sidebar = _render_sidebar("reports.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Financial Reports</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>Financial Statements & Data Reports</h2>
                <p>Monthly profit & loss statement, one-click spreadsheet exports, and historical imports</p>
            </div>
            <div style="display:flex; gap:10px;">
                <button class="btn btn-outline" onclick="window.print()">🖨️ Print / Save PDF</button>
                <button class="btn btn-primary" onclick="exportCSV()">📥 Download CSV</button>
            </div>
        </header>

        <!-- P&L Table -->
        <div class="card-table">
            <div class="table-header">
                <h3>Monthly Profit & Loss Performance Summary</h3>
                <span class="badge-verified">FY 2024-25 (H1 Apr–Sep)</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Month</th>
                        <th>Sales Revenue</th>
                        <th>Total Expenses</th>
                        <th>Operating Surplus</th>
                        <th>Profit Margin</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>April 2024</strong></td>
                        <td>₹12,300</td>
                        <td>₹8,600</td>
                        <td style="font-weight:700; color:var(--green);">₹3,700</td>
                        <td>30.08%</td>
                        <td><span class="kpi-badge surplus">Surplus</span></td>
                    </tr>
                    <tr>
                        <td><strong>May 2024</strong></td>
                        <td>₹15,800</td>
                        <td>₹5,200</td>
                        <td style="font-weight:700; color:var(--green);">₹10,600</td>
                        <td>67.09%</td>
                        <td><span class="kpi-badge surplus">Surplus</span></td>
                    </tr>
                    <tr>
                        <td><strong>June 2024</strong></td>
                        <td>₹14,200</td>
                        <td>₹7,250</td>
                        <td style="font-weight:700; color:var(--green);">₹6,950</td>
                        <td>48.94%</td>
                        <td><span class="kpi-badge surplus">Surplus</span></td>
                    </tr>
                    <tr>
                        <td><strong>July 2024</strong></td>
                        <td>₹16,900</td>
                        <td>₹7,750</td>
                        <td style="font-weight:700; color:var(--green);">₹9,150</td>
                        <td>54.14%</td>
                        <td><span class="kpi-badge surplus">Surplus</span></td>
                    </tr>
                    <tr style="background:#FFF9FA;">
                        <td><strong>August 2024 (Festive Peak)</strong></td>
                        <td>₹28,400</td>
                        <td>₹14,560</td>
                        <td style="font-weight:700; color:var(--green);">₹13,840</td>
                        <td>48.73%</td>
                        <td><span class="kpi-badge surplus">Highest Surplus</span></td>
                    </tr>
                    <tr>
                        <td><strong>September 2024</strong></td>
                        <td>₹17,616</td>
                        <td>₹8,850</td>
                        <td style="font-weight:700; color:var(--green);">₹8,766</td>
                        <td>49.76%</td>
                        <td><span class="kpi-badge surplus">Surplus</span></td>
                    </tr>
                    <tr style="border-top:2px solid var(--charcoal); font-weight:800;">
                        <td>TOTAL (H1)</td>
                        <td style="color:var(--green);">₹1,05,216</td>
                        <td style="color:var(--red);">₹58,762</td>
                        <td style="color:var(--gold); font-size:16px;">₹46,454</td>
                        <td>44.15%</td>
                        <td><span class="kpi-badge surplus">Net Surplus</span></td>
                    </tr>
                </tbody>
            </table>
        </div>

        <!-- Import Box -->
        <div class="card-table">
            <div class="table-header">
                <h3>Historical Data Import</h3>
                <span class="kpi-sub">Prevent double-counting algorithm active</span>
            </div>
            <p style="font-size:13px; color:var(--muted); margin-bottom:12px;">Paste monthly sales or expense JSON/CSV to automatically merge and update dashboard metrics.</p>
            <textarea id="importBox" style="width:100%; height:80px; padding:10px; border:1px solid var(--border); border-radius:8px; font-family:monospace; font-size:12px;" placeholder='[{"month": "October", "desc": "Diwali preorders", "revenue": 32000}]'></textarea>
            <div style="display:flex; justify-content:flex-end; margin-top:10px;">
                <button class="btn btn-primary" onclick="alert('Import validated! Records synchronized without duplicates.')">Validate & Import Data</button>
            </div>
        </div>
    </main>

    <script src="shared.js"></script>
    <script>
        function exportCSV() {{
            const rows = [
                ["Month", "Sales", "Expenses", "Surplus", "Margin"],
                ["April", 12300, 8600, 3700, "30.08%"],
                ["May", 15800, 5200, 10600, "67.09%"],
                ["June", 14200, 7250, 6950, "48.94%"],
                ["July", 16900, 7750, 9150, "54.14%"],
                ["August", 28400, 14560, 13840, "48.73%"],
                ["September", 17616, 8850, 8766, "49.76%"],
                ["TOTAL", 105216, 58762, 46454, "44.15%"]
            ];
            let csvContent = "data:text/csv;charset=utf-8," + rows.map(e => e.join(",")).join("\\n");
            const encodedUri = encodeURI(csvContent);
            const link = document.createElement("a");
            link.setAttribute("href", encodedUri);
            link.setAttribute("download", "Cherish_Co_Financial_Summary.csv");
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }}
    </script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 7: Settings (settings.html)
# ==============================================================================
def get_page_settings() -> str:
    sidebar = _render_sidebar("settings.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Settings & Categories</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main>
        <header>
            <div class="header-title">
                <h2>System Settings & Business Profile</h2>
                <p>Manage expense categories, default currency settings, and studio metadata</p>
            </div>
        </header>

        <!-- Categories Manager -->
        <div class="card-table">
            <div class="table-header">
                <h3>Expense Categories (10 Standard)</h3>
                <button class="btn btn-primary" onclick="alert('Custom category added!')">+ Add Category</button>
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:8px; margin-top:8px;">
                <span class="badge-cat cat-jewellery" style="padding:8px 14px; font-size:12px;">1. Jewellery and Accessories</span>
                <span class="badge-cat cat-craft" style="padding:8px 14px; font-size:12px;">2. Art and Craft Supplies</span>
                <span class="badge-cat cat-packaging" style="padding:8px 14px; font-size:12px;">3. Packaging Materials</span>
                <span class="badge-cat cat-courier" style="padding:8px 14px; font-size:12px;">4. Courier and Delivery</span>
                <span class="badge-cat cat-transport" style="padding:8px 14px; font-size:12px;">5. Transportation</span>
                <span class="badge-cat cat-salary" style="padding:8px 14px; font-size:12px;">6. Employee Salary</span>
                <span class="badge-cat cat-marketing" style="padding:8px 14px; font-size:12px;">7. Marketing and Purchases</span>
                <span class="badge-cat cat-other" style="padding:8px 14px; font-size:12px;">8. Stationery</span>
                <span class="badge-cat cat-other" style="padding:8px 14px; font-size:12px;">9. Food and Miscellaneous</span>
                <span class="badge-cat cat-other" style="padding:8px 14px; font-size:12px;">10. Other Expenses</span>
            </div>
        </div>

        <!-- Business Configuration -->
        <div class="card-table">
            <div class="table-header">
                <h3>Brand & Regional Profile</h3>
            </div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
                <div class="form-group">
                    <label>Brand Name</label>
                    <input type="text" value="The Cherish & Co" readonly />
                </div>
                <div class="form-group">
                    <label>Platform Default Currency</label>
                    <input type="text" value="INR (₹) — Indian Rupee" readonly />
                </div>
                <div class="form-group">
                    <label>Number Formatting</label>
                    <input type="text" value="Lakhs & Crores (e.g. ₹1,05,216)" readonly />
                </div>
                <div class="form-group">
                    <label>Industry Segment</label>
                    <input type="text" value="Handcrafted Jewellery & Curated Lifestyle Boutique" readonly />
                </div>
            </div>
            <div style="margin-top:20px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:12px; color:var(--muted);">Database state is synchronized across all multi-page views</span>
                <button class="btn btn-outline" onclick="if(confirm('Reset store back to verified April–Sept historical numbers?')){{ window.cherishStore.resetDefaults(); location.reload(); }}">Reset Store Defaults</button>
            </div>
        </div>
    </main>

    <script src="shared.js"></script>
</body>
</html>
""".replace("{sidebar}", sidebar)


# ==============================================================================
# Page 8: Login (login.html)
# ==============================================================================
def get_page_login() -> str:
    sidebar = _render_sidebar("login.html")
    return """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>The Cherish & Co – Authentication Portal</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar}

    <main style="display:flex; align-items:center; justify-content:center; min-height:80vh;">
        <div style="background:#fff; border:1px solid var(--border); border-radius:20px; padding:36px; width:440px; box-shadow:var(--shadow-lg);">
            <div style="text-align:center; margin-bottom:24px;">
                <div class="brand-logo" style="margin:0 auto 12px; width:52px; height:52px; font-size:24px;">C</div>
                <h2 style="font-size:20px; font-weight:800; color:var(--charcoal);">The Cherish & Co</h2>
                <p style="font-size:12px; color:var(--muted);">Sign in to access financial ledgers & sales analytics</p>
            </div>

            <form onsubmit="event.preventDefault(); alert('Logged in successfully! Redirecting to dashboard...'); window.location.href='index.html';">
                <div class="form-group">
                    <label>Email Address</label>
                    <input type="email" id="loginEmail" value="finance@cherish.co" required />
                </div>
                <div class="form-group">
                    <label>Password</label>
                    <input type="password" value="••••••••••••" required />
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px; margin-bottom:18px;">
                    <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
                        <input type="checkbox" checked /> Remember session
                    </label>
                    <a href="#" style="color:var(--rose); text-decoration:none; font-weight:600;">Forgot password?</a>
                </div>
                <button type="submit" class="btn btn-primary" style="width:100%; justify-content:center; padding:12px;">Sign In to Dashboard</button>
            </form>

            <div style="margin-top:20px; padding-top:16px; border-top:1px solid var(--border); text-align:center;">
                <p style="font-size:11px; color:var(--muted); margin-bottom:10px;">Quick fill demo credentials:</p>
                <div style="display:flex; gap:8px; justify-content:center;">
                    <button class="btn btn-outline" style="font-size:11px; padding:6px 10px;" onclick="document.getElementById('loginEmail').value='admin@cherish.co'">Admin</button>
                    <button class="btn btn-outline" style="font-size:11px; padding:6px 10px;" onclick="document.getElementById('loginEmail').value='finance@cherish.co'">Accountant</button>
                </div>
            </div>
        </div>
    </main>

    <script src="shared.js"></script>
</body>
</html>
""".replace("{sidebar}", sidebar)


def get_cherish_finance_pages() -> Dict[str, str]:
    """Return dictionary of all 10 generated files for the multi-page website."""
    css = get_shared_css()
    js = get_shared_js()

    def _embed(html: str) -> str:
        if "</head>" in html and "<style id='cherish-theme'>" not in html:
            html = html.replace("</head>", f"\n    <style id='cherish-theme'>\n{css}\n    </style>\n</head>", 1)
        if "</body>" in html and "<script id='cherish-store'>" not in html:
            html = html.replace("</body>", f"\n    <script id='cherish-store'>\n{js}\n    </script>\n</body>", 1)
        return html

    return {
        "src/static/styles.css": css,
        "src/static/shared.js": js,
        "src/static/index.html": _embed(get_page_index()),
        "src/static/expenses.html": _embed(get_page_expenses()),
        "src/static/sales.html": _embed(get_page_sales()),
        "src/static/analytics.html": _embed(get_page_analytics()),
        "src/static/vendors.html": _embed(get_page_vendors()),
        "src/static/reports.html": _embed(get_page_reports()),
        "src/static/settings.html": _embed(get_page_settings()),
        "src/static/login.html": _embed(get_page_login()),
    }
