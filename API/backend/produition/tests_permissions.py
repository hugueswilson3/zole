from django.test import TestCase
from django.urls import reverse
from produition.models import CustomUser

class UserPermissionTest(TestCase):
    def test_first_user_is_superuser(self):
        """Verify that the first user created is automatically a superuser."""
        user1 = CustomUser.objects.create_user(
            username='admin1',
            email='admin1@example.com',
            password='password123'
        )
        self.assertTrue(user1.is_superuser)
        self.assertTrue(user1.is_staff)

        user2 = CustomUser.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='password123'
        )
        self.assertFalse(user2.is_superuser)
        self.assertFalse(user2.is_staff)

    def test_user_management_access(self):
        """Verify that only superusers can access the user list."""
        admin = CustomUser.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='password123'
        )
        # First user is superuser
        self.client.login(username='admin', password='password123')
        response = self.client.get(reverse('user_list'))
        self.assertEqual(response.status_code, 200)
        self.client.logout()

        user = CustomUser.objects.create_user(
            username='regular',
            email='regular@example.com',
            password='password123'
        )
        self.client.login(username='regular', password='password123')
        response = self.client.get(reverse('user_list'))
        # Should redirect to tableau_de_bord with error
        self.assertEqual(response.status_code, 302)
        self.client.logout()

    def test_toggle_user_status(self):
        """Verify that superusers can deactivate other users."""
        admin = CustomUser.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='password123'
        )
        user = CustomUser.objects.create_user(
            username='togglemé',
            email='toggle@example.com',
            password='password123'
        )
        
        self.client.login(username='admin', password='password123')
        self.assertTrue(user.is_active)
        
        response = self.client.post(reverse('user_toggle_status', kwargs={'pk': user.pk}))
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        
        response = self.client.post(reverse('user_toggle_status', kwargs={'pk': user.pk}))
        user.refresh_from_db()
        self.assertTrue(user.is_active)

    def test_superuser_hub_redirection(self):
        """Verify that superusers are redirected to the hub from the dashboard."""
        admin = CustomUser.objects.create_user(
            username='super',
            email='super@example.com',
            password='password123'
        )
        self.client.login(username='super', password='password123')
        response = self.client.get(reverse('tableau_de_bord'))
        # Should redirect to superuser_hub
        self.assertRedirects(response, reverse('superuser_hub'))

    def test_superuser_hub_access(self):
        """Verify that the superuser hub is accessible and contains metrics."""
        admin = CustomUser.objects.create_user(
            username='boss',
            email='boss@example.com',
            password='password123'
        )
        self.client.login(username='boss', password='password123')
        response = self.client.get(reverse('superuser_hub'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total Users")
        self.assertContains(response, "Private Hub")

    def test_user_creation_view(self):
        """Verify that admins can create new users."""
        admin = CustomUser.objects.create_superuser('admin', 'admin@example.com', 'password')
        self.client.login(username='admin', password='password')
        response = self.client.post(reverse('user_add'), {
            'email': 'new@user.com',
            'username': 'newuser',
            'phone': '123456789',
            'password1': 'ComplexPass123!',
            'password2': 'ComplexPass123!'
        })
        self.assertEqual(CustomUser.objects.filter(email='new@user.com').count(), 1)

    def test_user_access_management(self):
        """Verify that admins can manage user groups."""
        admin = CustomUser.objects.create_superuser('boss2', 'boss2@example.com', 'password')
        user = CustomUser.objects.create_user('staffuser', 'staff@example.com', 'password')
        self.client.login(username='boss2', password='password')
        
        # The view should create groups on first load
        self.client.get(reverse('user_access', kwargs={'pk': user.pk}))
        from django.contrib.auth.models import Group
        self.assertTrue(Group.objects.exists())
        
        group = Group.objects.first()
        response = self.client.post(reverse('user_access', kwargs={'pk': user.pk}), {
            'groups': [group.pk],
            'is_staff': True
        })
        user.refresh_from_db()
        self.assertIn(group, user.groups.all())
        self.assertTrue(user.is_staff)
