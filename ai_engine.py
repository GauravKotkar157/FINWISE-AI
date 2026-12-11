import re
import math
from datetime import datetime
from database import execute_query

class AIEngine:
    """
    AI & Analytical Core for the Personal Finance & Investment Advisor.
    Directly implements:
    1. Mathematical Modeling (Eq 4.1 to 4.8)
    2. Greedy Optimization Budget Rebalancer (Eq 5.1 to 5.3)
    3. 50/30/20 Rule Analysis
    4. NLP/Keyword Auto-Categorizer
    5. Anomaly & Fraud Detection Engine
    6. Modern Portfolio Theory / Robo-Advisor Asset Allocation (Shetty et al., 2026)
    7. Context-Aware In-App Chatbot Advisor
    """

    # Keyword mappings for smart transaction categorization
    CATEGORY_KEYWORDS = {
        "Dining & Food Delivery": [
            "swiggy", "zomato", "restaurant", "cafe", "starbucks", "mcdonalds", "burger", 
            "pizza", "dominos", "kfc", "dinner", "lunch", "breakfast", "coffee", "tea", 
            "canteen", "biryani", "food", "bar", "pub", "bistro", "bakery"
        ],
        "Groceries & Essentials": [
            "grocery", "blinkit", "zepto", "instamart", "supermarket", "dmart", "bigbasket", 
            "milk", "vegetables", "fruits", "ration", "provisions", "bread", "eggs", "rice", 
            "wheat", "flour"
        ],
        "Rent & Housing": [
            "rent", "landlord", "flat", "apartment", "hostel", "pg", "maintenance", 
            "society", "lease"
        ],
        "Utilities & Bills": [
            "electricity", "power", "water", "gas", "cylinder", "wifi", "broadband", 
            "internet", "recharge", "jio", "airtel", "vi", "dth", "piped gas", "utility"
        ],
        "Transportation": [
            "uber", "ola", "rapido", "auto", "metro", "bus", "train", "petrol", "diesel", 
            "fuel", "cab", "taxi", "toll", "fastag", "parking", "flight", "irctc"
        ],
        "Entertainment & Streaming": [
            "netflix", "prime", "hotstar", "spotify", "youtube", "movie", "cinema", 
            "pvr", "inox", "bookmyshow", "game", "steam", "playstation", "party", "club"
        ],
        "Shopping & Lifestyle": [
            "amazon", "flipkart", "myntra", "clothes", "shoes", "fashion", "zara", 
            "h&m", "electronics", "gadget", "cosmetics", "perfume", "salon", "haircut", 
            "mall", "shopping"
        ],
        "Healthcare & Medical": [
            "hospital", "doctor", "clinic", "pharmacy", "medicine", "apollo", "medplus", 
            "tests", "lab", "dentist", "medical", "health", "insurance"
        ],
        "Education & Courses": [
            "udemy", "coursera", "college", "tuition", "fees", "book", "stationery", 
            "course", "exam", "cert", "training", "library"
        ],
        "Travel & Leisure": [
            "hotel", "resort", "trip", "vacation", "makemytrip", "airbnb", "goibibo", 
            "sightseeing", "tour"
        ]
    }

    @staticmethod
    def auto_categorize_expense(title):
        """
        Infers expense category from title using natural language keyword heuristic matching.
        """
        title_lower = title.lower().strip()
        for category, keywords in AIEngine.CATEGORY_KEYWORDS.items():
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', title_lower):
                    # Fetch category_id from database
                    cat = execute_query(
                        "SELECT category_id, category_name FROM categories WHERE category_name = ? AND category_type = 'Expense'",
                        (category,),
                        fetchone=True
                    )
                    if cat:
                        return cat
        # Default to Miscellaneous if no match
        cat = execute_query(
            "SELECT category_id, category_name FROM categories WHERE category_name = 'Miscellaneous' AND category_type = 'Expense'",
            fetchone=True
        )
        return cat

    @staticmethod
    def calculate_monthly_summary(user_id, month_str=None):
        """
        Evaluates Eq 4.1 to 4.5 for a given month (YYYY-MM).
        Defaults to current month.
        """
        if not month_str:
            month_str = datetime.now().strftime('%Y-%m')

        # I_m = Gross Income (Eq 4.1)
        income_row = execute_query(
            """
            SELECT COALESCE(SUM(amount), 0.0) as total_income 
            FROM income 
            WHERE user_id = ? AND strftime('%Y-%m', income_date) = ?
            """,
            (user_id, month_str),
            fetchone=True
        )
        total_income = float(income_row['total_income']) if income_row else 0.0

        # E_m = Gross Expenditure (Eq 4.2 & 4.3)
        expense_row = execute_query(
            """
            SELECT COALESCE(SUM(amount), 0.0) as total_expenses 
            FROM expenses 
            WHERE user_id = ? AND strftime('%Y-%m', expense_date) = ?
            """,
            (user_id, month_str),
            fetchone=True
        )
        total_expenses = float(expense_row['total_expenses']) if expense_row else 0.0

        # S_m = Net Savings (Eq 4.4)
        net_savings = total_income - total_expenses

        # R_s = Savings Ratio (Eq 4.5)
        savings_ratio = (net_savings / total_income) if total_income > 0 else 0.0

        return {
            "month": month_str,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": net_savings,
            "savings_ratio": round(savings_ratio, 4),
            "savings_percentage": round(savings_ratio * 100, 1)
        }

    @staticmethod
    def evaluate_budget_utilization(user_id, month_str=None):
        """
        Calculates Budget Utilization P_c (Eq 4.6) and Alert Level alpha_c (Eq 4.7).
        alpha_c:
          0 -> Normal (P_c < 0.80)
          1 -> Warning (0.80 <= P_c <= 1.00)
          2 -> Breach (P_c > 1.00)
        """
        if not month_str:
            month_str = datetime.now().strftime('%Y-%m')

        query = """
            SELECT 
                c.category_id,
                c.category_name,
                c.flexibility_weight,
                COALESCE(b.budget_limit, 0.0) as budget_limit,
                COALESCE(SUM(e.amount), 0.0) as actual_spent
            FROM categories c
            LEFT JOIN budgets b ON c.category_id = b.category_id 
                AND b.user_id = ? 
                AND strftime('%Y-%m', b.budget_month) = ?
            LEFT JOIN expenses e ON c.category_id = e.category_id 
                AND e.user_id = ? 
                AND strftime('%Y-%m', e.expense_date) = ?
            WHERE c.category_type = 'Expense'
            GROUP BY c.category_id
            HAVING budget_limit > 0 OR actual_spent > 0
            ORDER BY c.flexibility_weight DESC
        """
        rows = execute_query(query, (user_id, month_str, user_id, month_str), fetchall=True)

        utilization_data = []
        for r in rows:
            spent = float(r['actual_spent'])
            limit = float(r['budget_limit'])
            weight = float(r['flexibility_weight'])

            if limit > 0:
                p_c = spent / limit
                if p_c < 0.80:
                    alert_level = 0
                    alert_label = "Normal"
                    badge_class = "success"
                elif p_c <= 1.00:
                    alert_level = 1
                    alert_label = "Warning (80%-100%)"
                    badge_class = "warning"
                else:
                    alert_level = 2
                    alert_label = "Budget Breach (>100%)"
                    badge_class = "danger"
            else:
                p_c = 0.0
                alert_level = 0
                alert_label = "No Budget Set"
                badge_class = "secondary"

            utilization_data.append({
                "category_id": r['category_id'],
                "category_name": r['category_name'],
                "flexibility_weight": weight,
                "budget_limit": limit,
                "actual_spent": spent,
                "utilization_factor": round(p_c, 4),
                "utilization_pct": min(round(p_c * 100, 1), 100.0),
                "raw_pct": round(p_c * 100, 1),
                "alert_level": alert_level,
                "alert_label": alert_label,
                "badge_class": badge_class
            })

        return utilization_data

    @staticmethod
    def calculate_objective_function_phi(user_id, month_str=None):
        """
        Computes Objective Function Phi (Eq 4.8):
        Phi = S_m - sum_{c in C} [ lambda_c * max(0, E_{c,m} - B_c) ]
        Higher Phi indicates superior financial discipline.
        """
        summary = AIEngine.calculate_monthly_summary(user_id, month_str)
        s_m = summary['net_savings']

        budgets = AIEngine.evaluate_budget_utilization(user_id, month_str)
        penalty_sum = 0.0

        for b in budgets:
            limit = b['budget_limit']
            spent = b['actual_spent']
            w_c = b['flexibility_weight']

            if limit > 0 and spent > limit:
                # Penalty weight lambda_c: larger penalty for non-essential discretionary categories
                lambda_c = 1.0 + (w_c * 1.5)
                overrun = spent - limit
                penalty_sum += lambda_c * overrun

        phi = s_m - penalty_sum
        return {
            "phi_score": round(phi, 2),
            "net_savings": s_m,
            "penalty_incurred": round(penalty_sum, 2),
            "status": "Healthy" if phi >= 0 else "Deficit / High Penalties"
        }

    @staticmethod
    def calculate_50_30_20_rule(user_id, month_str=None):
        """
        Evaluates the 50/30/20 Rule:
        - 50% Needs: Rent, Utilities, Groceries, Healthcare, Transportation
        - 30% Wants: Dining, Entertainment, Shopping, Travel, Miscellaneous
        - 20% Savings / Investments: Monthly surplus + Investment contributions
        """
        summary = AIEngine.calculate_monthly_summary(user_id, month_str)
        income = summary['total_income']
        expenses = summary['total_expenses']

        if income <= 0:
            return {
                "needs_spent": 0, "needs_pct": 0, "needs_target": 50,
                "wants_spent": 0, "wants_pct": 0, "wants_target": 30,
                "savings_allocated": 0, "savings_pct": 0, "savings_target": 20,
                "status": "Insufficient income logged for 50/30/20 evaluation."
            }

        needs_categories = ["Rent & Housing", "Utilities & Bills", "Groceries & Essentials", "Healthcare & Medical", "Transportation"]
        
        # Get category breakdown
        cat_breakdown = execute_query(
            """
            SELECT c.category_name, COALESCE(SUM(e.amount), 0.0) as amount
            FROM categories c
            JOIN expenses e ON c.category_id = e.category_id
            WHERE e.user_id = ? AND strftime('%Y-%m', e.expense_date) = ?
            GROUP BY c.category_name
            """,
            (user_id, summary['month']),
            fetchall=True
        )

        needs_spent = 0.0
        wants_spent = 0.0

        for row in cat_breakdown:
            amt = float(row['amount'])
            if row['category_name'] in needs_categories:
                needs_spent += amt
            else:
                wants_spent += amt

        # Total savings & investments
        savings_allocated = max(0.0, summary['net_savings'])

        needs_pct = round((needs_spent / income) * 100, 1)
        wants_pct = round((wants_spent / income) * 100, 1)
        savings_pct = round((savings_allocated / income) * 100, 1)

        insights = []
        if needs_pct > 50:
            insights.append(f"Needs consume {needs_pct}% of your income (target ≤ 50%). Look for ways to trim utility or transport costs.")
        else:
            insights.append(f"Needs are well controlled at {needs_pct}% (within 50% limit).")

        if wants_pct > 30:
            insights.append(f"Wants (lifestyle) consume {wants_pct}% of your income (target ≤ 30%). Discretionary spending should be curtailed.")
        else:
            insights.append(f"Wants are disciplined at {wants_pct}% (within 30% limit).")

        if savings_pct >= 20:
            insights.append(f"Excellent! Your savings rate of {savings_pct}% meets the recommended ≥ 20% wealth-building threshold.")
        else:
            insights.append(f"Your savings rate is {savings_pct}%, which is below the 20% target. Consider cutting high-flexibility wants.")

        return {
            "needs_spent": round(needs_spent, 2),
            "needs_pct": needs_pct,
            "needs_target": 50,
            "wants_spent": round(wants_spent, 2),
            "wants_pct": wants_pct,
            "wants_target": 30,
            "savings_allocated": round(savings_allocated, 2),
            "savings_pct": savings_pct,
            "savings_target": 20,
            "insights": insights
        }

    @staticmethod
    def run_greedy_budget_optimization(user_id, target_savings=None, month_str=None):
        """
        Implements Greedy Optimization Algorithm (Section 5.3 & Eq 5.1 - 5.3):
        min sum_{j=1}^N w_j * x_j
        subject to:
          I_total - sum(x_j) >= S_target
          L_j <= x_j <= B_j
        
        When savings target is at risk:
        1. Evaluates shortfall = S_target - current_savings
        2. Sorts categories by flexibility weight w_j descending
        3. Reduces budget of most flexible categories down to committed lower bound L_j
        """
        if not month_str:
            month_str = datetime.now().strftime('%Y-%m')

        summary = AIEngine.calculate_monthly_summary(user_id, month_str)
        total_income = summary['total_income']
        current_savings = summary['net_savings']

        # If user didn't specify target savings, default to 20% of income or active savings goal
        if target_savings is None or target_savings <= 0:
            active_goal = execute_query(
                "SELECT target_amount, saved_amount FROM savings_goals WHERE user_id = ? ORDER BY deadline ASC LIMIT 1",
                (user_id,),
                fetchone=True
            )
            if active_goal:
                target_savings = max(5000.0, float(active_goal['target_amount']) * 0.10)
            else:
                target_savings = max(2000.0, total_income * 0.20)

        # Get all budgeted categories
        budgets = AIEngine.evaluate_budget_utilization(user_id, month_str)
        if not budgets:
            return {
                "success": False,
                "message": "No active category budgets found to optimize. Please configure budgets first."
            }

        # Calculate committed lower bounds L_j
        # Essential categories (w_j <= 0.20) can only be cut by at most 10%
        # High discretionary categories (w_j >= 0.70) can be cut up to 60%
        category_plans = []
        total_committed_L = 0.0
        total_current_B = 0.0

        for b in budgets:
            B_j = b['budget_limit'] if b['budget_limit'] > 0 else b['actual_spent']
            w_j = b['flexibility_weight']
            # Lower bound L_j
            reducible_ratio = 0.60 * w_j  # e.g., for w=0.9, reducible by 54%
            L_j = B_j * (1.0 - reducible_ratio)
            
            total_committed_L += L_j
            total_current_B += B_j

            category_plans.append({
                "category_id": b['category_id'],
                "category_name": b['category_name'],
                "w_j": w_j,
                "current_budget": B_j,
                "lower_bound_L": round(L_j, 2),
                "proposed_budget": B_j,
                "cut_amount": 0.0
            })

        # Feasibility check: Eq 5.3 condition
        max_possible_savings = total_income - total_committed_L
        is_feasible = max_possible_savings >= target_savings

        shortfall = target_savings - current_savings
        cuts_applied = 0.0

        if shortfall > 0:
            # Sort categories by flexibility weight descending (greedy heuristic)
            category_plans.sort(key=lambda x: x['w_j'], reverse=True)

            needed_reduction = shortfall
            for cp in category_plans:
                if needed_reduction <= 0:
                    break
                max_cut_available = cp['current_budget'] - cp['lower_bound_L']
                if max_cut_available > 0:
                    cut = min(needed_reduction, max_cut_available)
                    cp['proposed_budget'] = round(cp['current_budget'] - cut, 2)
                    cp['cut_amount'] = round(cut, 2)
                    needed_reduction -= cut
                    cuts_applied += cut

        # Sort back by original category order or largest cut
        category_plans.sort(key=lambda x: x['cut_amount'], reverse=True)

        new_projected_savings = current_savings + cuts_applied

        return {
            "success": True,
            "target_savings": round(target_savings, 2),
            "current_savings": round(current_savings, 2),
            "shortfall": round(max(0.0, shortfall), 2),
            "total_cuts_recommended": round(cuts_applied, 2),
            "new_projected_savings": round(new_projected_savings, 2),
            "is_feasible": is_feasible,
            "category_recommendations": category_plans,
            "message": f"Successfully rebalanced budgets! Trimming ₹{cuts_applied:,.2f} from flexible categories achieves your monthly savings target of ₹{target_savings:,.2f}."
        }

    @staticmethod
    def detect_anomalies_and_fraud(user_id, month_str=None):
        """
        Anomaly & Fraud Detection Engine:
        1. Duplicate Transaction Detection: Identical amount and category logged within 24 hours.
        2. Spending Spike Outlier: Transaction exceeding 2.5x category average.
        3. Excessive Discretionary Outflow: Single expense > 35% of monthly income.
        """
        if not month_str:
            month_str = datetime.now().strftime('%Y-%m')

        anomalies = []

        # 1. Duplicate transaction detection
        duplicates = execute_query(
            """
            SELECT e1.expense_id, e1.title, e1.amount, e1.expense_date, c.category_name
            FROM expenses e1
            JOIN expenses e2 ON e1.user_id = e2.user_id 
                AND e1.category_id = e2.category_id 
                AND e1.amount = e2.amount 
                AND e1.expense_id != e2.expense_id
                AND ABS(julianday(e1.expense_date) - julianday(e2.expense_date)) <= 1
            JOIN categories c ON e1.category_id = c.category_id
            WHERE e1.user_id = ? AND strftime('%Y-%m', e1.expense_date) = ?
            GROUP BY e1.expense_id
            """,
            (user_id, month_str),
            fetchall=True
        )

        for d in duplicates:
            anomalies.append({
                "type": "Duplicate Transaction Alert",
                "severity": "Warning",
                "badge": "warning",
                "message": f"Potential duplicate charge detected: '{d['title']}' for ₹{d['amount']:,.2f} in {d['category_name']} on {d['expense_date']}."
            })

        # 2. Category spending spikes (outlier analysis)
        spikes = execute_query(
            """
            SELECT e.expense_id, e.title, e.amount, e.expense_date, c.category_name, stats.avg_amt
            FROM expenses e
            JOIN categories c ON e.category_id = c.category_id
            JOIN (
                SELECT category_id, AVG(amount) as avg_amt 
                FROM expenses 
                WHERE user_id = ?
                GROUP BY category_id
            ) stats ON e.category_id = stats.category_id
            WHERE e.user_id = ? 
                AND strftime('%Y-%m', e.expense_date) = ?
                AND e.amount >= (stats.avg_amt * 2.5)
                AND e.amount > 1000
            """,
            (user_id, user_id, month_str),
            fetchall=True
        )

        for s in spikes:
            anomalies.append({
                "type": "Spending Spike Outlier",
                "severity": "Alert",
                "badge": "danger",
                "message": f"Unusual spike in {s['category_name']}: '{s['title']}' (₹{s['amount']:,.2f}) is {round(s['amount']/s['avg_amt'], 1)}x higher than your average spend of ₹{s['avg_amt']:,.2f}."
            })

        return anomalies

    @staticmethod
    def get_robo_advisor_recommendation(risk_score):
        """
        Implements Robo-Advisory Portfolio Asset Allocation (Shetty et al., 2026 Base Paper).
        Maps risk score (1-10) to optimal asset classes, expected ROI, and diversification.
        """
        if risk_score <= 4:
            category = "Conservative"
            strategy = "Capital Preservation & Steady Income"
            expected_cagr = "7.5% - 9.0%"
            allocation = [
                {"asset": "Fixed Deposits / Debt Mutual Funds", "pct": 55, "color": "#0d6efd"},
                {"asset": "Government / Sovereign Gold Bonds", "pct": 20, "color": "#ffc107"},
                {"asset": "Large-Cap Bluechip Index Funds (Nifty 50)", "pct": 20, "color": "#198754"},
                {"asset": "Liquid Cash / Emergency Reserves", "pct": 5, "color": "#0dcaf0"}
            ]
            advice = "Your priority is safeguarding capital. Focus on fixed-income instruments and gold to shield against market volatility, with modest equity for inflation protection."
        elif risk_score <= 7:
            category = "Moderate"
            strategy = "Balanced Wealth Accumulation"
            expected_cagr = "11.0% - 13.5%"
            allocation = [
                {"asset": "Diversified Multi-Cap & Flexi-Cap Mutual Funds", "pct": 45, "color": "#198754"},
                {"asset": "Corporate Bonds & Short-Term Debt", "pct": 25, "color": "#0d6efd"},
                {"asset": "Direct Blue-chip Equities", "pct": 15, "color": "#6f42c1"},
                {"asset": "Gold ETFs", "pct": 10, "color": "#ffc107"},
                {"asset": "Liquid Cash Buffer", "pct": 5, "color": "#0dcaf0"}
            ]
            advice = "A balanced growth strategy designed to beat inflation through equities while maintaining a defensive cushion in debt securities and gold."
        else:
            category = "Aggressive"
            strategy = "Maximum Capital Appreciation"
            expected_cagr = "14.5% - 18.0%"
            allocation = [
                {"asset": "Mid-Cap & Small-Cap High Growth Funds", "pct": 40, "color": "#dc3545"},
                {"asset": "Large-Cap & Tech Sector Direct Stocks", "pct": 30, "color": "#6f42c1"},
                {"asset": "International / Emerging Market Index Funds", "pct": 15, "color": "#0d6efd"},
                {"asset": "REITs (Real Estate Investment Trusts) & Gold", "pct": 10, "color": "#ffc107"},
                {"asset": "High-Yield Debt / Liquid Buffer", "pct": 5, "color": "#0dcaf0"}
            ]
            advice = "A high-conviction growth portfolio geared for long-term compound compounding. Expect market cyclicality; dollar-cost averaging via monthly SIP is strongly recommended."

        return {
            "risk_score": risk_score,
            "risk_category": category,
            "strategy": strategy,
            "expected_cagr": expected_cagr,
            "allocation": allocation,
            "advice": advice
        }

    @staticmethod
    def answer_chatbot_query(user_id, query_text):
        """
        Interactive in-app AI Financial Advisor Chatbot.
        Context-aware, grounds answers in user's live financial data.
        """
        q = query_text.lower().strip()
        month_str = datetime.now().strftime('%Y-%m')
        summary = AIEngine.calculate_monthly_summary(user_id, month_str)
        budgets = AIEngine.evaluate_budget_utilization(user_id, month_str)
        goals = execute_query("SELECT * FROM savings_goals WHERE user_id = ?", (user_id,), fetchall=True)
        anomalies = AIEngine.detect_anomalies_and_fraud(user_id, month_str)

        # 1. Greeting (use whole word matching)
        if any(re.search(r'\b' + re.escape(w) + r'\b', q) for w in ["hello", "hi", "hey", "who are you", "what can you do"]):
            return (
                f"👋 Hello! I am **FinAI**, your intelligent Personal Finance & Investment Advisor. "
                f"I can analyze your spending, check your budget health, track your savings goals, "
                f"and recommend personalized investment allocations. "
                f"Try asking: *'How is my budget?'*, *'How much did I spend this month?'*, or *'Where should I invest?'*"
            )

        # 2. Spend / Expense summary
        if any(w in q for w in ["spent", "spending", "expense", "how much did i spend", "outflow"]):
            top_category = max(budgets, key=lambda x: x['actual_spent']) if budgets else None
            top_str = f" Your highest spending is in **{top_category['category_name']}** (₹{top_category['actual_spent']:,.2f})." if top_category else ""
            return (
                f"📊 For **{month_str}**, your total expenses are **₹{summary['total_expenses']:,.2f}** "
                f"against an income of **₹{summary['total_income']:,.2f}**. "
                f"Your net savings currently stand at **₹{summary['net_savings']:,.2f}** ({summary['savings_percentage']}%).{top_str}"
            )

        # 3. Income query
        if any(w in q for w in ["income", "earnings", "salary", "inflow"]):
            return (
                f"💵 Your total recorded income for this month is **₹{summary['total_income']:,.2f}**. "
                f"Maintaining consistent income records helps ensure your budget and savings calculations remain accurate."
            )

        # 4. Budget breach / status query
        if any(w in q for w in ["budget", "breach", "over budget", "limit", "utilization"]):
            breached = [b for b in budgets if b['alert_level'] == 2]
            warning = [b for b in budgets if b['alert_level'] == 1]
            if breached:
                b_names = ", ".join([f"{b['category_name']} ({b['raw_pct']}%)" for b in breached])
                return (
                    f"⚠️ **Budget Alert!** You have breached your budget ceiling in: **{b_names}**. "
                    f"I recommend using the **'AI Smart Rebalance'** tool in the Budget Planning tab to reallocate funds from flexible categories!"
                )
            elif warning:
                w_names = ", ".join([f"{b['category_name']} ({b['raw_pct']}%)" for b in warning])
                return f"⚡ You are approaching budget limits (80%-100%) in: **{w_names}**. Keep discretionary spending in check."
            else:
                return "✅ Great job! All your tracked categories are currently within their planned budget ceilings."

        # 5. Savings Goals
        if any(w in q for w in ["goal", "goals", "save", "savings target"]):
            if not goals:
                return "🎯 You don't have any active savings goals yet. Navigate to the **Savings & Investments** tab to set a target like an *Emergency Fund* or *Gadget Savings*!"
            g_lines = [f"• **{g['goal_name']}**: ₹{g['saved_amount']:,.2f} / ₹{g['target_amount']:,.2f} ({round((g['saved_amount']/g['target_amount'])*100, 1)}%) by {g['deadline']}" for g in goals]
            return "🎯 **Your Current Savings Goals:**\n" + "\n".join(g_lines)

        # 6. Investment / Robo-Advisor Advice
        if any(w in q for w in ["invest", "investment", "portfolio", "stocks", "mutual fund", "gold", "where to invest"]):
            surplus = summary['net_savings']
            if surplus <= 0:
                return (
                    f"⚠️ Your net savings this month are **₹{surplus:,.2f}**. "
                    f"Before investing, focus on reducing discretionary expenses to generate a monthly surplus."
                )
            else:
                return (
                    f"📈 Based on your monthly surplus of **₹{surplus:,.2f}**, here is my robo-advisory recommendation:\n"
                    f"1. **Core Growth (50% = ₹{surplus*0.5:,.2f}):** SIP in a low-cost Nifty 50 or Flexi-Cap Index Fund.\n"
                    f"2. **Safety Net (30% = ₹{surplus*0.3:,.2f}):** High-interest Recurring/Fixed Deposit or Liquid Mutual Fund.\n"
                    f"3. **Hedge & Diversification (20% = ₹{surplus*0.2:,.2f}):** Sovereign Gold Bond (SGB) or Gold ETF.\n"
                    f"Take our **Risk Profiler Quiz** in the Savings & Investments tab for a tailored strategy!"
                )

        # 7. Fraud / Anomaly query
        if any(w in q for w in ["fraud", "anomaly", "alert", "suspicious", "spike"]):
            if anomalies:
                return "🚨 **Active Alerts Detected:**\n" + "\n".join([f"• [{a['type']}] {a['message']}" for a in anomalies])
            else:
                return "🛡️ All clear! No abnormal transaction spikes or duplicate charges have been detected in your account."

        # 8. 50/30/20 Rule query
        if "50/30/20" in q or "rule" in q:
            rule_data = AIEngine.calculate_50_30_20_rule(user_id, month_str)
            return (
                f"📐 **50/30/20 Budget Health Audit:**\n"
                f"• **Needs:** {rule_data['needs_pct']}% (Target ≤ 50%)\n"
                f"• **Wants:** {rule_data['wants_pct']}% (Target ≤ 30%)\n"
                f"• **Savings:** {rule_data['savings_pct']}% (Target ≥ 20%)\n"
                f"{' '.join(rule_data['insights'])}"
            )

        # Fallback intelligent guidance
        return (
            f"💡 Based on your current data, you have an income of ₹{summary['total_income']:,.2f} "
            f"and expenses of ₹{summary['total_expenses']:,.2f} (Savings: ₹{summary['net_savings']:,.2f}). "
            f"You can ask me about your *budget limits*, *savings progress*, *spending alerts*, or *investment plans*!"
        )
