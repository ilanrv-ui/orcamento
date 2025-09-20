from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

TARGET_GROUPS = {
    'admin': 'all',
    'gestor_orcamento': {
        'core': ['costcenter', 'account', 'importedfile', 'actualexpense'],
        'budget': ['budgetversion', 'budgetline'],
    },
    'operacional': {
        'core': ['costcenter', 'account', 'importedfile', 'actualexpense'],
        'budget': ['budgetversion', 'budgetline'],
    },
}

class Command(BaseCommand):
    help = 'Create RBAC groups and assign permissions: admin, gestor_orcamento, operacional.'

    def handle(self, *args, **options):
        # Ensure groups exist
        groups = {name: Group.objects.get_or_create(name=name)[0] for name in TARGET_GROUPS.keys()}

        # Admin gets all perms
        if TARGET_GROUPS['admin'] == 'all':
            all_perms = Permission.objects.all()
            groups['admin'].permissions.set(all_perms)
            self.stdout.write(self.style.SUCCESS('Assigned ALL permissions to group: admin'))

        # Build permission sets for manager and operational
        manager_perms = []
        operational_perms = []

        # Helper to fetch perms by model labels
        def get_perms(app_label, model_name, codename_prefixes):
            model_ct = ContentType.objects.filter(app_label=app_label, model=model_name).first()
            if not model_ct:
                return []
            return list(Permission.objects.filter(content_type=model_ct, codename__regex=f"^({'|'.join(codename_prefixes)})_"))

        # gestor_orcamento: add, change, view
        for app_label, models in TARGET_GROUPS['gestor_orcamento'].items():
            for model in models:
                manager_perms += get_perms(app_label, model, ['add', 'change', 'view'])
        groups['gestor_orcamento'].permissions.set(manager_perms)
        self.stdout.write(self.style.SUCCESS(f'Assigned {len(manager_perms)} perms to gestor_orcamento'))

        # operacional: view only
        for app_label, models in TARGET_GROUPS['operacional'].items():
            for model in models:
                operational_perms += get_perms(app_label, model, ['view'])
        groups['operacional'].permissions.set(operational_perms)
        self.stdout.write(self.style.SUCCESS(f'Assigned {len(operational_perms)} perms to operacional'))

        self.stdout.write(self.style.SUCCESS('RBAC groups seeded.'))
