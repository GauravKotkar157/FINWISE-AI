import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from database import init_db, execute_query
from config import Config

def seed_demo_data(force=False):
    """
    Seeds comprehensive data matching the FinWise AI dashboard design:
    - User: Gaurav Kotkar (gaurav / password123)
    - Total Income: ₹75,000
    - Total Expenses: ₹26,250
    - Total Balance: ₹48,750
    - Savings: ₹22,500
    - Total Investments: ₹1,50,000 (Stocks 45%, Mutual Funds 35%, Crypto 15%, Others 5%)
    - Goals: Europe Trip (70%), New Car (40%)
    """
    init_db()

    if force:
        execute_query("DELETE FROM users WHERE username = 'gaurav'", commit=True)
    else:
        existing = execute_query("SELECT user_id FROM users WHERE username = 'gaurav'", fetchone=True)
        if existing:
            return existing['user_id']

    # 1. Create User
    user_id = execute_query(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        ("gaurav", "gaurav.kotkar@example.com", generate_password_hash("password123")),
        commit=True
    )
    print(f"[Seed] Created user 'gaurav' with ID {user_id}")

    # Fetch categories
    cats = execute_query("SELECT category_id, category_name FROM categories", fetchall=True)
    cat_map = {c['category_name']: c['category_id'] for c in cats}

    today = datetime.now()
    cur_month = today.strftime('%Y-%m')

    # 2. Incomes (Total = ₹75,000)
    incomes = [
        ("Salary", 70000.00, f"{cur_month}-01", "Primary Tech Salary Inflow"),
        ("Freelance", 5000.00, f"{cur_month}-10", "Consulting & Dev Services")
    ]
    for cat_name, amt, date_str, desc in incomes:
        cid = cat_map.get(cat_name, 1)
        execute_query(
            "INSERT INTO income (user_id, category_id, amount, income_date, description) VALUES (?, ?, ?, ?, ?)",
            (user_id, cid, amt, date_str, desc),
            commit=True
        )

    # 3. Expenses (Total = ₹26,250)
    # Food: ₹8,400 (32%), Shopping: ₹6,200 (24%), Travel: ₹4,725 (18%), Bills: ₹3,675 (14%), Others: ₹3,250 (12%)
    expenses = [
        # Food & Dining (₹8,400)
        ("Dining & Food Delivery", "Gourmet Restaurant & Dinner", 5200.00, f"{cur_month}-05"),
        ("Dining & Food Delivery", "Swiggy & Quick Deliveries", 3200.00, f"{cur_month}-12"),
        # Shopping & Lifestyle (₹6,200)
        ("Shopping & Lifestyle", "Zara Wardrobe & Apparel", 4200.00, f"{cur_month}-08"),
        ("Shopping & Lifestyle", "Amazon Essentials & Gadgets", 2000.00, f"{cur_month}-15"),
        # Travel & Transport (₹4,725)
        ("Travel & Leisure", "Flight Ticket Booking", 3500.00, f"{cur_month}-09"),
        ("Transportation", "Uber & City Commute", 1225.00, f"{cur_month}-14"),
        # Bills & Utilities (₹3,675)
        ("Utilities & Bills", "Electricity & Fiber Internet", 2425.00, f"{cur_month}-03"),
        ("Utilities & Bills", "Mobile Postpaid & Water", 1250.00, f"{cur_month}-04"),
        # Others / Entertainment (₹3,250)
        ("Entertainment & Streaming", "Netflix, Spotify & Movies", 1750.00, f"{cur_month}-07"),
        ("Miscellaneous", "Books & Miscellaneous Costs", 1500.00, f"{cur_month}-18")
    ]

    for cat_name, title, amt, exp_date in expenses:
        cid = cat_map.get(cat_name, 11)
        execute_query(
            "INSERT INTO expenses (user_id, category_id, title, amount, expense_date) VALUES (?, ?, ?, ?, ?)",
            (user_id, cid, title, amt, exp_date),
            commit=True
        )

    # 4. Budgets
    budgets = [
        ("Dining & Food Delivery", 8000.00),
        ("Shopping & Lifestyle", 5500.00), # Exceeded to trigger AI advice
        ("Travel & Leisure", 5000.00),
        ("Utilities & Bills", 4000.00),
        ("Transportation", 2500.00),
        ("Entertainment & Streaming", 2000.00)
    ]
    for cat_name, b_limit in budgets:
        cid = cat_map.get(cat_name, 1)
        execute_query(
            "INSERT INTO budgets (user_id, category_id, budget_limit, budget_month) VALUES (?, ?, ?, ?)",
            (user_id, cid, b_limit, f"{cur_month}-01"),
            commit=True
        )

    # 5. Savings Goals (from screenshot: Europe Trip ₹70,000 / ₹1,00,000, New Car ₹3,20,000 / ₹8,00,000)
    goals = [
        ("Europe Trip", 100000.00, 70000.00, (today + timedelta(days=90)).strftime('%Y-%m-%d')),
        ("New Car", 800000.00, 320000.00, (today + timedelta(days=240)).strftime('%Y-%m-%d')),
        ("Emergency Fund", 150000.00, 110000.00, (today + timedelta(days=120)).strftime('%Y-%m-%d'))
    ]
    for g_name, target, saved, deadline in goals:
        execute_query(
            "INSERT INTO savings_goals (user_id, goal_name, target_amount, saved_amount, deadline) VALUES (?, ?, ?, ?, ?)",
            (user_id, g_name, target, saved, deadline),
            commit=True
        )

    # 6. Investment Holdings (Total = ₹1,50,000: Stocks 45%, Mutual Funds 35%, Crypto 15%, Others 5%)
    investments = [
        ("Stocks (Tech & Large-Cap)", 67500.00, f"{cur_month}-02"),
        ("Mutual Funds (Nifty 50 & Flexicap)", 52500.00, f"{cur_month}-03"),
        ("Crypto (BTC & ETH)", 22500.00, f"{cur_month}-05"),
        ("Gold & Commodities", 7500.00, f"{cur_month}-06")
    ]
    for inv_type, amt, inv_date in investments:
        execute_query(
            "INSERT INTO investments (user_id, investment_type, amount_invested, invested_on) VALUES (?, ?, ?, ?)",
            (user_id, inv_type, amt, inv_date),
            commit=True
        )

    # 7. Risk Profile
    execute_query(
        """
        INSERT OR REPLACE INTO risk_profiles 
        (user_id, risk_score, risk_category, time_horizon, preferred_assets) 
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, 7, "Moderate Growth", "3-5 Years", "Stocks, Mutual Funds, Crypto, Gold"),
        commit=True
    )

    print("[Seed] Successfully seeded FinWise AI data!")
    return user_id

if __name__ == "__main__":
    seed_demo_data(force=True)
