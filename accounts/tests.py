from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group, User

from budget.models import BudgetVersion


class RBACTests(TestCase):
    def setUp(self):
        # Groups
        self.grp_admin = Group.objects.create(name='admin')
        self.grp_manager = Group.objects.create(name='gestor_orcamento')
        self.grp_oper = Group.objects.create(name='operacional')
        # Users
        self.admin = User.objects.create_user('adm', password='12345678', is_staff=True)
        self.admin.groups.add(self.grp_admin)
        self.manager = User.objects.create_user('gestor', password='12345678')
        self.manager.groups.add(self.grp_manager)
        self.oper = User.objects.create_user('oper', password='12345678')
        self.oper.groups.add(self.grp_oper)

    def test_operational_cannot_post_budget(self):
        self.client.login(username='oper', password='12345678')
        url = reverse('budget:version_create')
        resp = self.client.post(url, {
            'name': 'BUD',
            'year': 2026,
            'is_active': True,
        })
        self.assertEqual(resp.status_code, 403)

    def test_manager_can_create_budget(self):
        self.client.login(username='gestor', password='12345678')
        url = reverse('budget:version_create')
        resp = self.client.post(url, {
            'name': 'B2026',
            'year': 2026,
            'is_active': True,
        })
        # Redirect to list on success
        self.assertIn(resp.status_code, (302, 303))
        self.assertTrue(BudgetVersion.objects.filter(name='B2026', year=2026).exists())
