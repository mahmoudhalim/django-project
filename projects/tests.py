from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from .models import Project


class ProjectModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='owner@example.com', password='pass123', is_active=True)

    def test_create_project(self):
        project = Project.objects.create(
            owner=self.user,
            title='Test Project',
            details='A test project',
            total_target=10000,
            end_time=timezone.now() + timedelta(days=30),
        )
        self.assertEqual(project.title, 'Test Project')
        self.assertEqual(project.total_raised(), 0)
        self.assertEqual(project.progress_percent(), 0)

    def test_progress_percent_capped(self):
        project = Project.objects.create(
            owner=self.user,
            title='Progress Test',
            details='Testing progress',
            total_target=100,
            end_time=timezone.now() + timedelta(days=30),
        )
        from donations.models import Donation
        Donation.objects.create(donor=self.user, project=project, amount=150)
        self.assertEqual(project.progress_percent(), 100)

    def test_end_time_before_start_time(self):
        project = Project(
            owner=self.user,
            title='Invalid',
            details='Bad dates',
            total_target=1000,
            start_time=timezone.now() + timedelta(days=10),
            end_time=timezone.now(),
        )
        with self.assertRaises(Exception):
            project.full_clean()


class ProjectViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='owner@example.com', password='pass123', is_active=True)
        self.client.login(email='owner@example.com', password='pass123')
        self.project = Project.objects.create(
            owner=self.user,
            title='Visible Project',
            details='Should be visible',
            total_target=5000,
            end_time=timezone.now() + timedelta(days=30),
        )

    def test_project_list(self):
        response = self.client.get(reverse('projects:project_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Visible Project')

    def test_project_detail(self):
        response = self.client.get(reverse('projects:project_detail', kwargs={'pk': self.project.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Visible Project')

    def test_create_project_view(self):
        response = self.client.get(reverse('projects:project_create'))
        self.assertEqual(response.status_code, 200)

    def test_non_owner_cannot_edit(self):
        other = User.objects.create_user(email='other@example.com', password='pass123', is_active=True)
        self.client.login(email='other@example.com', password='pass123')
        response = self.client.get(reverse('projects:project_update', kwargs={'pk': self.project.pk}))
        self.assertEqual(response.status_code, 403)

    def test_non_owner_cannot_delete(self):
        other = User.objects.create_user(email='other2@example.com', password='pass123', is_active=True)
        self.client.login(email='other2@example.com', password='pass123')
        response = self.client.get(reverse('projects:project_delete', kwargs={'pk': self.project.pk}))
        self.assertEqual(response.status_code, 403)


class ProjectSearchTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='owner@example.com', password='pass123', is_active=True)
        Project.objects.create(
            owner=self.user, title='Older Project',
            details='Old', total_target=100,
            end_time=timezone.now() - timedelta(days=30),
        )
        Project.objects.create(
            owner=self.user, title='Newer Project',
            details='New', total_target=200,
            end_time=timezone.now() + timedelta(days=25),
        )

    def test_date_filter(self):
        from datetime import date
        response = self.client.get(reverse('projects:project_list'), {
            'start_date': date.today() - timedelta(days=1),
        })
        self.assertContains(response, 'Newer Project')
