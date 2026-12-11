import unittest
from app import app
from database import init_db, execute_query
from seed_data import seed_demo_data

class FinWiseAITestSuite(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()
        init_db()
        self.user_id = seed_demo_data(force=False)

    def test_01_landing_page(self):
        resp = self.client.get('/', follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'FinWise AI', resp.data)

    def test_02_login_and_dashboard(self):
        resp = self.client.post('/login', data={
            'username': 'gaurav',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'FinWise AI', resp.data)
        self.assertIn(b'Hello, Gaurav!', resp.data)

    def test_03_transactions_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/transactions')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Financial Transactions', resp.data)

    def test_04_analytics_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/analytics')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Financial Analytics', resp.data)

    def test_05_investments_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/investments')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Investment Portfolio', resp.data)

    def test_06_goals_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/goals')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Savings Milestones', resp.data)

    def test_07_advisor_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/advisor')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'AI Financial Advisor', resp.data)

    def test_08_reports_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/reports')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Financial Statements', resp.data)

    def test_09_settings_page(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.get('/settings')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Profile Information', resp.data)

    def test_10_chatbot_api(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.post('/api/chatbot', json={'query': 'How much did I spend this month?'})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('total expenses are', data['response'])

    def test_11_auto_categorize_api(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'
        
        resp = self.client.post('/api/auto-categorize', json={'title': 'Zomato Biryani Lunch'})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['category_name'], 'Dining & Food Delivery')

    def test_12_custom_category_transaction(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'

        # Test adding expense with manual custom category
        resp = self.client.post('/transactions/add', data={
            'type': 'Expense',
            'title': 'Equinox Gym Annual Fee',
            'amount': '3200',
            'date': '2026-11-28',
            'category_id': 'other',
            'custom_category': 'Fitness & Sports'
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        # Check category was created
        cat = execute_query("SELECT * FROM categories WHERE category_name = ?", ('Fitness & Sports',), fetchone=True)
        self.assertIsNotNone(cat)
        self.assertEqual(cat['category_type'], 'Expense')

        # Clean up
        execute_query("DELETE FROM expenses WHERE title = ?", ('Equinox Gym Annual Fee',), commit=True)
        execute_query("DELETE FROM categories WHERE category_name = ?", ('Fitness & Sports',), commit=True)

    def test_13_analytics_periods(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'

        for p in ['monthly', 'quarterly', 'yearly']:
            resp = self.client.get(f'/analytics?period={p}')
            self.assertEqual(resp.status_code, 200)
            self.assertIn(b'Financial Analytics', resp.data)

    def test_14_reports_tabs(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'

        for t in ['monthly', 'yearly', 'tax']:
            resp = self.client.get(f'/reports?tab={t}')
            self.assertEqual(resp.status_code, 200)

    def test_15_global_search_api(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'

        resp = self.client.get('/api/search?q=Salary')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(len(data['results']) > 0)

    def test_16_goal_contribution(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = 'gaurav'
            sess['email'] = 'gaurav.kotkar@example.com'

        goal = execute_query("SELECT goal_id, saved_amount FROM savings_goals WHERE user_id = ? LIMIT 1", (self.user_id,), fetchone=True)
        gid = goal['goal_id']
        old_val = float(goal['saved_amount'])
        resp = self.client.post(f'/goals/contribute/{gid}', data={'amount': '2000'}, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        updated_goal = execute_query("SELECT saved_amount FROM savings_goals WHERE goal_id = ?", (gid,), fetchone=True)
        self.assertEqual(float(updated_goal['saved_amount']), old_val + 2000)

        # Reset back
        execute_query("UPDATE savings_goals SET saved_amount = ? WHERE goal_id = ?", (old_val, gid), commit=True)

if __name__ == '__main__':
    unittest.main()
