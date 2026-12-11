# FinWise AI: Personal Finance & Investment Advisor
**Plan • Save • Invest**  
*A modern, AI-powered FinTech ecosystem for personal wealth management, automated budgeting, and intelligent investment advisory.*

---

## 🚀 1-Click Launch Instructions

### Option 1: Double-Click Launcher (Windows)
Double-click the **`run.bat`** file in this folder.  
It will automatically start the server and open **`http://127.0.0.1:5000`** in your default web browser.

### Option 2: Command Line Launch
```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Launch the application
python app.py
```
Open **`http://127.0.0.1:5000`** in your browser.

### 🔑 Demo Account Credentials
Click **"Instant Demo Sign In (Gaurav Kotkar)"** on the login screen, or sign in manually with:
* **Username:** `gaurav`
* **Password:** `password123`

---

## 🎨 Dashboard Architecture & Layout (FinWise AI Design)

The application matches the dark-themed futuristic dashboard layout:

1. **Left Navigation Sidebar:**
   * **Brand Header:** FinWise AI (Plan • Save • Invest)
   * **Navigation Items:** Dashboard, Transactions, Analytics, Investments, Goals, AI Advisor, Reports, Settings, Logout
   * **Pro Tier Card:** *"Upgrade to Pro - Get advanced insights & premium features!"*
2. **Top Navigation Header:**
   * Global Search Bar (*"Search anything..."*)
   * Notification Center with indicator badge
   * Profile Avatar & Dropdown (*"Gaurav Kotkar"*)
3. **Greeting Bar:**
   * *"Hello, Gaurav! 👋 - Here's your financial overview for this month"*
   * Quote Banner: *“Smart choices today, a wealthier tomorrow.”*
4. **Top 4 Metric Cards (with Real-time Sparkline Waves):**
   * **Total Balance:** `₹48,750` (+12%)
   * **Total Income:** `₹75,000` (+8%)
   * **Total Expenses:** `₹26,250` (+5%)
   * **Savings:** `₹22,500` (+15%)
5. **Row 2 Cards:**
   * **Expense Overview:** Interactive Donut Chart with center summary (`₹26,250 / This Month`) and breakdown: Food (32%), Shopping (24%), Travel (18%), Bills (14%), Others (12%).
   * **Spending Trend:** Dual-line glow chart comparing Income (green) vs Expenses (purple) with interactive May tooltips.
   * **AI Financial Advisor:** Robot avatar illustration with proactive spending advice (*"You're on track! Consider reducing shopping expenses by 15% this month."*).
6. **Row 3 Cards:**
   * **Analytics Dashboard:** 4 Growth Badges (+18% Income Growth, -7% Expense Growth, 87% Savings Rate, +20% Investment Growth) & Category-wise vertical bar chart.
   * **Investment Portfolio:** Donut chart (`₹1,50,000 Total Investment`) with breakdown: Stocks (45%), Mutual Funds (35%), Crypto (15%), Others (5%), with performance indicators (+22.5%).
   * **Savings Goals:** Visual progress cards with milestone thumbnails: Europe Trip (70%, ₹70,000 / ₹1,00,000) and New Car (40%, ₹3,20,000 / ₹8,00,000).
   * **AI Chat Assistant:** Live embedded conversational AI with quick suggestion chips (*Investment Tips*, *Budget Plan*, *Risk Analysis*) and instant response generation.
7. **Row 4 Cards:**
   * **Reports & Downloads:** Tabbed report generator (Monthly, Yearly, Tax Summary) with PDF print and CSV download.
   * **Settings Preview:** Account details, 2FA security status, and encryption badges.
   * **Callout Banner:** *"Take Control of Your Finances - Track. Plan. Invest. Grow."*

---

## 🛠️ Technology Stack
* **Backend:** Python Flask
* **Frontend:** HTML5, CSS3, Bootstrap 5, Chart.js 4.4, Bootstrap Icons
* **Database:** SQLite (local zero-configuration persistence)
* **AI Algorithms:**
  * NLP & Keyword heuristics for expense auto-categorization
  * Greedy Optimization for budget rebalancing
  * Statistical Z-score anomaly & duplicate transaction radar
  * Modern Portfolio Theory asset allocation (Robo-Advisor)
