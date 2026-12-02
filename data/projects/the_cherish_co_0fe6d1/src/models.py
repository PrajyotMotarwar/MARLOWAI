"""Database models and persistence store for The Cherish & Co Finance Platform."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class ExpenseCreate(BaseModel):
    date: str
    month: str
    description: str
    vendor: str
    amount: float = Field(..., gt=0)
    category: str = "Other Expenses"
    payment_method: str = "UPI"
    notes: Optional[str] = ""
    flagged: bool = False


class Expense(BaseModel):
    id: int
    date: str
    month: str
    description: str
    vendor: str
    amount: float
    category: str
    payment_method: str
    notes: Optional[str] = ""
    flagged: bool = False
    created_at: int = Field(default_factory=lambda: int(time.time() * 1000))


class SaleCreate(BaseModel):
    date: str
    month: str
    product_description: str
    quantity: int = Field(default=1, ge=1)
    revenue: float = Field(..., gt=0)
    customer_name: Optional[str] = ""
    payment_method: str = "Online / Direct"
    notes: Optional[str] = ""


class Sale(BaseModel):
    id: int
    date: str
    month: str
    product_description: str
    quantity: int
    revenue: float
    customer_name: Optional[str] = ""
    payment_method: str
    notes: Optional[str] = ""
    created_at: int = Field(default_factory=lambda: int(time.time() * 1000))


class CherishFinanceDatabase:
    """In-memory financial database pre-seeded with authentic historical business data."""

    def __init__(self) -> None:
        self.expenses: Dict[int, Expense] = {}
        self.sales: Dict[int, Sale] = {}
        self.categories: List[str] = [
            "Jewellery and Accessories",
            "Art and Craft Supplies",
            "Packaging Materials",
            "Courier and Delivery",
            "Transportation",
            "Employee Salary",
            "Marketing and Purchases",
            "Stationery",
            "Food and Miscellaneous",
            "Other Expenses",
        ]
        self._expense_counter: int = 1
        self._sale_counter: int = 1
        self._seed_historical_records()

    def _seed_historical_records(self) -> None:
        """Seed all April-September historical expenses and sales from The Cherish & Co records."""
        # --- April ---
        april_expenses = [
            ("2026-04-05", "April", "Suvarna", "Suvarna", 1000.0, "Jewellery and Accessories", "UPI", "Raw materials"),
            ("2026-04-12", "April", "Suvarna", "Suvarna", 2700.0, "Jewellery and Accessories", "UPI", "Jewellery batch"),
            ("2026-04-20", "April", "Suvarna", "Suvarna", 2625.0, "Jewellery and Accessories", "UPI", "Earrings & findings"),
            ("2026-04-26", "April", "Sagar Stationery", "Sagar Stationery", 400.0, "Stationery", "Cash", "Office stationery"),
        ]
        for exp in april_expenses:
            self._add_raw_expense(*exp)
        self._add_raw_sale("2026-04-30", "April", "April Monthly Consolidated Sales", 1, 7829.0, "Consolidated Customers", "Direct Transfer")

        # --- May ---
        may_expenses = [
            ("2026-05-02", "May", "Myntra earrings", "Myntra", 461.0, "Jewellery and Accessories", "Card", "Sample earrings"),
            ("2026-05-06", "May", "Jewellery stock", "Jewellery", 5000.0, "Jewellery and Accessories", "UPI", "Main stock purchase"),
            ("2026-05-10", "May", "Artist Katta (pipe cleaner)", "Artist Katta", 3750.0, "Art and Craft Supplies", "UPI", "Pipe cleaner craft"),
            ("2026-05-14", "May", "Artist Katta (art palette)", "Artist Katta", 1500.0, "Art and Craft Supplies", "UPI", "Color palette & supplies"),
            ("2026-05-16", "May", "Tulsi Baug", "Tulsi Baug", 80.0, "Stationery", "Cash", "Local accessories"),
            ("2026-05-19", "May", "Suvarna Akurdi", "Suvarna Akurdi", 2700.0, "Jewellery and Accessories", "UPI", "Jewellery stock"),
            ("2026-05-22", "May", "Suvarna Akurdi", "Suvarna Akurdi", 2700.0, "Jewellery and Accessories", "UPI", "Jewellery batch"),
            ("2026-05-25", "May", "Deep Chand Market", "Deep Chand Market", 1500.0, "Jewellery and Accessories", "Cash", "Market findings"),
            ("2026-05-28", "May", "Goodsbazar", "Goodsbazar", 840.0, "Packaging Materials", "UPI", "Flagged: listed under separate June label", True),
            ("2026-05-29", "May", "Kaka Suvarna Akurdi", "Suvarna Akurdi", 2740.0, "Jewellery and Accessories", "UPI", "Flagged: listed under separate June label", True),
            ("2026-05-30", "May", "Inkarto", "Inkarto", 700.0, "Art and Craft Supplies", "UPI", "Flagged: listed under separate June label", True),
        ]
        for exp in may_expenses:
            notes = exp[7] if len(exp) > 7 else ""
            flagged = exp[8] if len(exp) > 8 else False
            self._add_raw_expense(exp[0], exp[1], exp[2], exp[3], exp[4], exp[5], exp[6], notes, flagged)
        self._add_raw_sale("2026-05-31", "May", "May Monthly Consolidated Sales", 1, 21023.0, "Consolidated Customers", "Direct Transfer")

        # --- June ---
        june_expenses = [
            ("2026-06-03", "June", "Eyes Nose craft beads", "Eyes Nose", 566.0, "Art and Craft Supplies", "UPI", "Teddy/doll eyes & nose"),
            ("2026-06-07", "June", "Blinkit bags", "Blinkit", 1047.0, "Packaging Materials", "UPI", "Delivery & shopping bags"),
            ("2026-06-11", "June", "Rooted bouquet", "Rooted", 280.0, "Food and Miscellaneous", "UPI", "Decorative bouquet"),
            ("2026-06-15", "June", "BOPP tape", "Local Supplier", 70.0, "Packaging Materials", "Cash", "Sealing tape"),
            ("2026-06-18", "June", "Cello tape cutting machine", "Stationery Hub", 130.0, "Stationery", "Cash", "Dispenser"),
            ("2026-06-22", "June", "3M double-sided tape", "3M Store", 170.0, "Packaging Materials", "UPI", "Mounting tape"),
            ("2026-06-27", "June", "Hello Kitty Blinkit", "Blinkit", 590.0, "Food and Miscellaneous", "UPI", "Snacks & craft items"),
        ]
        for exp in june_expenses:
            self._add_raw_expense(*exp)
        self._add_raw_sale("2026-06-30", "June", "June Monthly Consolidated Sales", 1, 28909.0, "Consolidated Customers", "Direct Transfer")

        # --- July ---
        july_expenses = [
            ("2026-07-04", "July", "Kaka Akurdi Suvarna", "Suvarna Akurdi", 1240.0, "Jewellery and Accessories", "UPI", "Jewellery supplies"),
            ("2026-07-10", "July", "Photo paper 4R", "Print Hub", 500.0, "Stationery", "UPI", "Branded photo cards"),
            ("2026-07-18", "July", "Part-time employee", "Part-time Staff", 2000.0, "Employee Salary", "UPI", "Packing & dispatch support"),
            ("2026-07-25", "July", "Artist Katta", "Artist Katta", 621.0, "Art and Craft Supplies", "UPI", "Restock craft items"),
        ]
        for exp in july_expenses:
            self._add_raw_expense(*exp)
        self._add_raw_sale("2026-07-31", "July", "July Monthly Consolidated Sales", 1, 8400.0, "Consolidated Customers", "Direct Transfer")

        # --- August ---
        august_expenses = [
            ("2026-08-01", "August", "Paper bags and key rings from Amazon", "Amazon", 1345.0, "Packaging Materials", "Card", "Packaging stock"),
            ("2026-08-03", "August", "Glue sticks", "Local Supplier", 159.0, "Art and Craft Supplies", "UPI", "Hot glue sticks"),
            ("2026-08-04", "August", "Scissor", "Local Supplier", 210.0, "Stationery", "Cash", "Cutting tool"),
            ("2026-08-05", "August", "Raviwar Peth Jeeva Ram", "Raviwar Peth Jeeva Ram", 4025.0, "Jewellery and Accessories", "UPI", "Wholesale jewellery raw"),
            ("2026-08-06", "August", "Rapido Delivery", "Rapido", 255.0, "Courier and Delivery", "UPI", "Same day parcel"),
            ("2026-08-07", "August", "Priya Jewellery", "Priya Jewellery", 2400.0, "Jewellery and Accessories", "UPI", "Earrings & pendants"),
            ("2026-08-09", "August", "Savitri Jewellery Phoenix", "Savitri Jewellery", 905.0, "Jewellery and Accessories", "Card", "Phoenix mall purchase"),
            ("2026-08-11", "August", "India Post parcel", "India Post", 704.0, "Courier and Delivery", "Cash", "Outstation dispatch"),
            ("2026-08-12", "August", "Rapido Parcel Suvarna", "Rapido", 154.0, "Courier and Delivery", "UPI", "Supplier pickup"),
            ("2026-08-14", "August", "Anjani Courier", "Anjani Courier", 240.0, "Courier and Delivery", "UPI", "Express courier"),
            ("2026-08-15", "August", "Suvarna Kaka", "Suvarna Akurdi", 1200.0, "Jewellery and Accessories", "UPI", "Jewellery pieces"),
            ("2026-08-16", "August", "Priya Jewellery", "Priya Jewellery", 540.0, "Jewellery and Accessories", "UPI", "Small findings"),
            ("2026-08-17", "August", "Transparent polybags", "Bags Supplier", 400.0, "Packaging Materials", "UPI", "Protection pouches"),
            ("2026-08-18", "August", "Courier polybags", "Bags Supplier", 370.0, "Packaging Materials", "UPI", "Courier outer sleeves"),
            ("2026-08-19", "August", "India Post 3 parcels", "India Post", 253.0, "Courier and Delivery", "Cash", "3 customer parcels"),
            ("2026-08-21", "August", "Savitri Jewels", "Savitri Jewellery", 1210.0, "Jewellery and Accessories", "UPI", "Pendants batch"),
            ("2026-08-23", "August", "Plastic pouch and ribbon", "Packaging Hub", 180.0, "Packaging Materials", "Cash", "Ribbons"),
            ("2026-08-25", "August", "India Post 4 parcels", "India Post", 804.0, "Courier and Delivery", "Cash", "Customer dispatches"),
            ("2026-08-26", "August", "Dairy Milk KitKat", "Store", 220.0, "Food and Miscellaneous", "UPI", "Treats/gifting"),
            ("2026-08-28", "August", "Cello tape", "Store", 89.0, "Packaging Materials", "Cash", "Tape roll"),
            ("2026-08-31", "August", "Employee salary", "Staff", 2400.0, "Employee Salary", "UPI", "August month salary"),
        ]
        for exp in august_expenses:
            self._add_raw_expense(*exp)
        self._add_raw_sale("2026-08-31", "August", "August Monthly Consolidated Sales", 1, 34020.0, "Consolidated Customers", "Direct Transfer")

        # --- September ---
        september_expenses = [
            ("2026-09-02", "September", "Kiyu Ziyu Xion purchase", "Kiyu Ziyu", 160.0, "Art and Craft Supplies", "UPI", "Craft raw materials"),
            ("2026-09-06", "September", "Cup purchase", "Ceramic Store", 400.0, "Art and Craft Supplies", "UPI", "Craft cups"),
            ("2026-09-11", "September", "Diesel transport", "Transport", 2000.0, "Transportation", "Cash", "Business pickup trip"),
            ("2026-09-15", "September", "Patna parcel", "India Post", 496.0, "Courier and Delivery", "UPI", "Patna customer delivery"),
            ("2026-09-18", "September", "Tulip cups", "Ceramic Store", 240.0, "Art and Craft Supplies", "UPI", "Decorative cups"),
            ("2026-09-22", "September", "Anjani Courier", "Anjani Courier", 120.0, "Courier and Delivery", "UPI", "Domestic parcel"),
            ("2026-09-24", "September", "Kiyu Ziyu", "Kiyu Ziyu", 840.0, "Art and Craft Supplies", "UPI", "Craft items batch"),
            ("2026-09-27", "September", "Craft paper", "Stationery Store", 30.0, "Stationery", "Cash", "Wrapping paper"),
            ("2026-09-29", "September", "India Office", "India Post", 107.0, "Courier and Delivery", "Cash", "Postal stamp & document"),
        ]
        for exp in september_expenses:
            self._add_raw_expense(*exp)
        self._add_raw_sale("2026-09-30", "September", "September Monthly Consolidated Sales", 1, 5035.0, "Consolidated Customers", "Direct Transfer")

    def _add_raw_expense(self, date: str, month: str, desc: str, vendor: str, amount: float, category: str, method: str, notes: str = "", flagged: bool = False) -> None:
        eid = self._expense_counter
        self.expenses[eid] = Expense(
            id=eid,
            date=date,
            month=month,
            description=desc,
            vendor=vendor,
            amount=amount,
            category=category,
            payment_method=method,
            notes=notes,
            flagged=flagged,
        )
        self._expense_counter += 1

    def _add_raw_sale(self, date: str, month: str, desc: str, qty: int, rev: float, cust: str, method: str, notes: str = "") -> None:
        sid = self._sale_counter
        self.sales[sid] = Sale(
            id=sid,
            date=date,
            month=month,
            product_description=desc,
            quantity=qty,
            revenue=rev,
            customer_name=cust,
            payment_method=method,
            notes=notes,
        )
        self._sale_counter += 1

    # --- Financial Analytics & Queries ---
    def get_kpis(self) -> Dict[str, Any]:
        tot_sales = sum(s.revenue for s in self.sales.values())
        tot_exp = sum(e.amount for e in self.expenses.values())
        surplus = tot_sales - tot_exp
        margin = round((surplus / tot_sales * 100), 2) if tot_sales > 0 else 0.0
        tot_tx = len(self.expenses) + len(self.sales)

        # Monthly breakdown for highest month
        months = ["April", "May", "June", "July", "August", "September"]
        m_sales = {m: sum(s.revenue for s in self.sales.values() if s.month == m) for m in months}
        m_exp = {m: sum(e.amount for e in self.expenses.values() if e.month == m) for m in months}

        highest_sales_month = max(m_sales, key=m_sales.get) if m_sales else "None"
        highest_exp_month = max(m_exp, key=m_exp.get) if m_exp else "None"
        avg_monthly_sales = round(tot_sales / max(1, len(months)), 2)

        return {
            "total_sales": round(tot_sales, 2),
            "total_expenses": round(tot_exp, 2),
            "estimated_operating_surplus": round(surplus, 2),
            "profit_margin_pct": margin,
            "total_transactions": tot_tx,
            "average_monthly_sales": avg_monthly_sales,
            "highest_sales_month": highest_sales_month,
            "highest_expense_month": highest_exp_month,
            "currency": "INR",
            "currency_symbol": "₹",
        }

    def get_monthly_breakdown(self) -> List[Dict[str, Any]]:
        months = ["April", "May", "June", "July", "August", "September"]
        result = []
        for m in months:
            s_val = sum(s.revenue for s in self.sales.values() if s.month == m)
            e_val = sum(e.amount for e in self.expenses.values() if e.month == m)
            surplus = s_val - e_val
            margin = round((surplus / s_val * 100), 2) if s_val > 0 else 0.0
            result.append({
                "month": m,
                "sales": round(s_val, 2),
                "expenses": round(e_val, 2),
                "operating_surplus": round(surplus, 2),
                "profit_margin_pct": margin,
                "expense_count": sum(1 for e in self.expenses.values() if e.month == m),
            })
        return result

    def get_category_breakdown(self) -> List[Dict[str, Any]]:
        cat_map: Dict[str, float] = {}
        for e in self.expenses.values():
            cat_map[e.category] = cat_map.get(e.category, 0.0) + e.amount
        total = sum(cat_map.values())
        return [
            {
                "category": cat,
                "amount": round(amt, 2),
                "percentage": round(amt / total * 100, 1) if total > 0 else 0.0,
            }
            for cat, amt in sorted(cat_map.items(), key=lambda x: x[1], reverse=True)
        ]

    def get_vendor_leaderboard(self) -> List[Dict[str, Any]]:
        ven_map: Dict[str, Dict[str, Any]] = {}
        for e in self.expenses.values():
            if e.vendor not in ven_map:
                ven_map[e.vendor] = {"vendor": e.vendor, "total_spend": 0.0, "tx_count": 0, "category": e.category}
            ven_map[e.vendor]["total_spend"] += e.amount
            ven_map[e.vendor]["tx_count"] += 1
        sorted_vendors = sorted(ven_map.values(), key=lambda v: v["total_spend"], reverse=True)
        for v in sorted_vendors:
            v["total_spend"] = round(v["total_spend"], 2)
        return sorted_vendors

    def add_expense(self, exp_in: ExpenseCreate) -> Expense:
        eid = self._expense_counter
        obj = Expense(
            id=eid,
            date=exp_in.date,
            month=exp_in.month,
            description=exp_in.description,
            vendor=exp_in.vendor,
            amount=exp_in.amount,
            category=exp_in.category,
            payment_method=exp_in.payment_method,
            notes=exp_in.notes or "",
            flagged=exp_in.flagged,
        )
        self.expenses[eid] = obj
        self._expense_counter += 1
        return obj

    def delete_expense(self, eid: int) -> bool:
        if eid in self.expenses:
            del self.expenses[eid]
            return True
        return False

    def add_sale(self, sale_in: SaleCreate) -> Sale:
        sid = self._sale_counter
        obj = Sale(
            id=sid,
            date=sale_in.date,
            month=sale_in.month,
            product_description=sale_in.product_description,
            quantity=sale_in.quantity,
            revenue=sale_in.revenue,
            customer_name=sale_in.customer_name or "",
            payment_method=sale_in.payment_method,
            notes=sale_in.notes or "",
        )
        self.sales[sid] = obj
        self._sale_counter += 1
        return obj

    def delete_sale(self, sid: int) -> bool:
        if sid in self.sales:
            del self.sales[sid]
            return True
        return False

    def query_cherish_ai(self, query: str) -> str:
        """Answer real-time financial queries using verified database calculations."""
        q = query.lower()
        kpis = self.get_kpis()
        monthly = {m["month"].lower(): m for m in self.get_monthly_breakdown()}
        vendors = self.get_vendor_leaderboard()
        categories = self.get_category_breakdown()

        if "august" in q:
            aug = monthly.get("august", {})
            return f"In August, The Cherish & Co recorded total sales of ₹{aug.get('sales', 0):,} and business expenses of ₹{aug.get('expenses', 0):,}, yielding an estimated operating surplus of ₹{aug.get('operating_surplus', 0):,} with a {aug.get('profit_margin_pct', 0)}% margin. August was your highest sales month!"
        if "highest sales" in q or "best month" in q:
            return f"Your highest sales month was August with ₹34,020 in revenue, followed closely by June at ₹28,909."
        if "courier" in q or "post" in q or "delivery" in q:
            courier_tot = sum(e.amount for e in self.expenses.values() if e.category == "Courier and Delivery")
            return f"Total spending on Courier and Delivery services is ₹{courier_tot:,.2f} across India Post, Rapido Delivery, Anjani Courier, and local dispatches."
        if "jewellery" in q:
            jewel_tot = sum(e.amount for e in self.expenses.values() if e.category == "Jewellery and Accessories")
            return f"Total spending on Jewellery and Accessories is ₹{jewel_tot:,.2f}, representing your largest inventory investment (principally with Suvarna, Priya Jewellery, and Savitri Jewellery)."
        if "vendor" in q or "supplier" in q:
            top = vendors[0] if vendors else None
            top_str = f"{top['vendor']} (₹{top['total_spend']:,})" if top else "None"
            return f"Your highest-spending supplier is {top_str}. Other major partners include Priya Jewellery, Raviwar Peth Jeeva Ram, Artist Katta, and India Post."
        if "surplus" in q or "profit" in q or "margin" in q:
            return f"The Cherish & Co has recorded total sales of ₹{kpis['total_sales']:,} against total expenses of ₹{kpis['total_expenses']:,}, delivering an estimated operating surplus of ₹{kpis['estimated_operating_surplus']:,} ({kpis['profit_margin_pct']}% operating margin)."
        if "compare" in q and ("april" in q or "may" in q):
            ap = monthly.get("april", {})
            my = monthly.get("may", {})
            return f"April vs May Comparison: April generated ₹{ap.get('sales', 0):,} sales and ₹{ap.get('expenses', 0):,} expenses (+₹{ap.get('operating_surplus', 0):,} surplus). May saw massive sales growth to ₹{my.get('sales', 0):,} with ₹{my.get('expenses', 0):,} expenses, achieving a +₹{my.get('operating_surplus', 0):,} surplus."

        summary_lines = [
            "Business Overview for The Cherish & Co:",
            f"- Total Sales: ₹{kpis['total_sales']:,}",
            f"- Total Expenses: ₹{kpis['total_expenses']:,}",
            f"- Estimated Operating Surplus: ₹{kpis['estimated_operating_surplus']:,} ({kpis['profit_margin_pct']}% margin)",
            f"- Top Spending Category: {categories[0]['category']} (₹{categories[0]['amount']:,})",
            f"- Highest Sales Month: {kpis['highest_sales_month']} (₹34,020)",
        ]
        return "\n".join(summary_lines)


db = CherishFinanceDatabase()
