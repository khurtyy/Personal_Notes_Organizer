from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountViewTests(TestCase):
    def test_registration_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'password1': 'TestPass123!',
                'password2': 'TestPass123!',
            },
        )

        self.assertRedirects(response, reverse('note_list'))
        self.assertTrue(User.objects.filter(username='newuser').exists())
        self.assertTrue('_auth_user_id' in self.client.session)

    def test_login_with_valid_credentials(self):
        User.objects.create_user(username='loginuser', password='TestPass123!')

        response = self.client.post(
            reverse('login'),
            {
                'username': 'loginuser',
                'password': 'TestPass123!',
            },
        )

        self.assertRedirects(response, reverse('note_list'))
        self.assertTrue('_auth_user_id' in self.client.session)

    def test_logout_logs_out_authenticated_user(self):
        User.objects.create_user(username='logoutuser', password='TestPass123!')
        self.client.login(username='logoutuser', password='TestPass123!')

        response = self.client.get(reverse('logout'))

        self.assertRedirects(response, reverse('login'))
        self.assertFalse('_auth_user_id' in self.client.session)

    def test_authenticated_user_is_redirected_from_login(self):
        User.objects.create_user(username='existing', password='TestPass123!')
        self.client.login(username='existing', password='TestPass123!')

        response = self.client.get(reverse('login'))

        self.assertRedirects(response, reverse('note_list'))
