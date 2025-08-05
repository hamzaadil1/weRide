import unittest
import requests

class TestDashboardRoute(unittest.TestCase):

    BASE_URL = "http://localhost:5000"

    def test_real_dashboard(self):
        response = requests.get(f"{self.BASE_URL}/dashboard")
        self.assertEqual(response.status_code, 200)
        self.assertIn('Free Voice System', response.text)

    def test_arrival_call_trigger(self):
        phone = "1234567890"
        response = requests.post(f"{self.BASE_URL}/arrival", data={'phone': phone})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Arrival call triggered", response.text)

    def test_feedback_call_trigger(self):
        phone = "1234567890"
        response = requests.post(f"{self.BASE_URL}/feedback", data={'phone': phone})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Feedback call sent", response.text)

if __name__ == '__main__':
    unittest.main()
