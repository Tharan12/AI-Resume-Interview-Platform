from django.test import TestCase, Client
from django.contrib.auth.models import User
class PlatformSmokeTests(TestCase):
    def setUp(self): self.user=User.objects.create_user(username='tester',password='StrongPass123!')
    def test_home_is_public(self): self.assertEqual(self.client.get('/').status_code,200)
    def test_login_and_dashboard(self):
        self.assertTrue(self.client.login(username='tester',password='StrongPass123!'))
        self.assertEqual(self.client.get('/dashboard/').status_code,200)
    def test_tools_require_login(self):
        self.assertEqual(self.client.get('/ats/').status_code,302)
        self.assertEqual(self.client.get('/interview/').status_code,302)
