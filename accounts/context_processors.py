from django.contrib.auth.models import Group

ADMIN = 'admin'
GESTOR = 'gestor_orcamento'
OPERACIONAL = 'operacional'
LEGACY_ADMIN = 'Admin'
LEGACY_OPERATOR = 'Operator'

def role_flags(request):
    user = request.user
    flags = {
        'is_admin_role': False,
        'is_gestor_role': False,
        'is_operacional_role': False,
    }
    if not user.is_authenticated:
        return flags
    names = set(user.groups.values_list('name', flat=True))
    flags['is_admin_role'] = user.is_staff or (ADMIN in names) or ('Admin' in names)
    flags['is_gestor_role'] = (GESTOR in names) or (LEGACY_OPERATOR in names) or flags['is_admin_role']
    flags['is_operacional_role'] = (OPERACIONAL in names) and not flags['is_admin_role']
    return flags
