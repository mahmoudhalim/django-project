from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from projects.models import Project
from .models import Donation


class DonationTest(TestCase):
    def setUp(self):
        self.donor = User.objects.create_user(email='donor@example.com', password='pass123', is_active=True)
        self.owner = User.objects.create_user(email='owner@example.com', password='pass123', is_active=True)
        self.project = Project.objects.create(
            owner=self.owner,
            title='Fund Me',
            details='Need funding',
            total_target=10000,
            start_time=timezone.now(),
            end_time=timezone.now() + timedelta(days=30),
        )
        self.client.login(email='donor@example.com', password='pass123')

    def test_successful_donation(self):
        response = self.client.post(reverse('donations:donate', kwargs={'pk': self.project.pk}), {'amount': 500})
        self.assertRedirects(response, reverse('projects:project_detail', kwargs={'pk': self.project.pk}))
        self.assertEqual(self.project.total_raised(), 500)

    def test_donation_expired_project(self):
        self.project.end_time = timezone.now() - timedelta(days=1)
        self.project.save()
        response = self.client.post(reverse('donations:donate', kwargs={'pk': self.project.pk}), {'amount': 100})
        self.assertRedirects(response, reverse('projects:project_detail', kwargs={'pk': self.project.pk}))
        self.assertEqual(self.project.total_raised(), 0)

    def test_negative_donation_rejected(self):
        response = self.client.post(reverse('donations:donate', kwargs={'pk': self.project.pk}), {'amount': -50})
        self.assertRedirects(response, reverse('projects:project_detail', kwargs={'pk': self.project.pk}))

    def test_total_raised_calculation(self):
        Donation.objects.create(donor=self.donor, project=self.project, amount=1000)
        Donation.objects.create(donor=self.donor, project=self.project, amount=2000)
        self.assertEqual(self.project.total_raised(), 3000)

    def test_backer_count(self):
        other = User.objects.create_user(email='other@example.com', password='pass123', is_active=True)
        Donation.objects.create(donor=self.donor, project=self.project, amount=500)
        Donation.objects.create(donor=other, project=self.project, amount=300)
        self.assertEqual(self.project.backer_count(), 2)

    def test_unauthenticated_donation_redirects(self):
        self.client.logout()
        response = self.client.post(reverse('donations:donate', kwargs={'pk': self.project.pk}), {'amount': 100})
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('donations:donate', kwargs={'pk': self.project.pk})}")
