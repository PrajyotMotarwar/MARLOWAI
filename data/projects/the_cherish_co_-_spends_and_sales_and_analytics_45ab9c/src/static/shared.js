// The Cherish & Co – Centralized Multi-Page Data Engine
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
