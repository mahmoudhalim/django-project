from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from .models import User
from .views import account_activation_token


class UserModelTest(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(email='test@example.com', password='pass123')
        self.assertEqual(user.email, 'test@example.com')
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_staff)

    def test_create_superuser(self):
        user = User.objects.create_superuser(email='admin@example.com', password='admin123')
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_email_unique(self):
        User.objects.create_user(email='same@example.com', password='pass123')
        with self.assertRaises(Exception):
            User.objects.create_user(email='same@example.com', password='pass456')


class RegistrationViewTest(TestCase):
    def test_registration_page_loads(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_successful_registration(self):
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john@example.com',
            'password': 'StrongP@ss1',
            'confirm_password': 'StrongP@ss1',
            'phone_number': '01012345678',
        }
        response = self.client.post(reverse('accounts:register'), data)
        self.assertRedirects(response, reverse('accounts:activation_sent'))
        user = User.objects.get(email='john@example.com')
        self.assertFalse(user.is_active)

    def test_password_mismatch(self):
        data = {
            'email': 'john@example.com',
            'password': 'pass123',
            'confirm_password': 'pass456',
        }
        response = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Passwords do not match')

    def test_duplicate_email(self):
        User.objects.create_user(email='dup@example.com', password='pass123')
        data = {
            'email': 'dup@example.com',
            'password': 'pass123',
            'confirm_password': 'pass123',
        }
        response = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Email already registered')

    def test_any_phone_accepted(self):
        data = {
            'email': 'test@example.com',
            'password': 'pass123',
            'confirm_password': 'pass123',
            'phone_number': '12345',
        }
        response = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(response.status_code, 302)


class ActivationFlowTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='activate@example.com', password='pass123')

    def test_valid_activation(self):
        uidb64 = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = account_activation_token.make_token(self.user)
        response = self.client.get(reverse('accounts:activate', kwargs={'uidb64': uidb64, 'token': token}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/activation_success.html')
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)

    def test_invalid_token(self):
        uidb64 = urlsafe_base64_encode(force_bytes(self.user.pk))
        response = self.client.get(reverse('accounts:activate', kwargs={'uidb64': uidb64, 'token': 'invalid-token'}))
        self.assertRedirects(response, reverse('accounts:activation_invalid'))


class LoginBlockedTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='inactive@example.com', password='pass123')

    def test_inactive_user_cannot_login(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'inactive@example.com',
            'password': 'pass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'not yet activated')

    def test_active_user_can_login(self):
        self.user.is_active = True
        self.user.save()
        response = self.client.post(reverse('accounts:login'), {
            'username': 'inactive@example.com',
            'password': 'pass123',
        })
        self.assertRedirects(response, reverse('home'))
