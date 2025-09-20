from django.contrib.auth import get_user_model

from .models import UserStatusLog

ADMIN_GROUP_NAME = 'Admin'
OPERATOR_GROUP_NAME = 'Operator'
GESTOR_GROUP_NAME = 'gestor_orcamento'
OPERATIONAL_GROUP_NAME = 'operacional'

User = get_user_model()


def is_admin(user: User) -> bool:
    if not user.is_authenticated:
        return False
    return bool(
        user.is_superuser
        or user.is_staff
        or user.groups.filter(name=ADMIN_GROUP_NAME).exists()
    )


def is_operator(user: User) -> bool:
    if not user.is_authenticated:
        return False
    if is_admin(user):
        return True
    # Legacy "Operator" or new gestor_orcamento
    return user.groups.filter(name__in=[OPERATOR_GROUP_NAME, GESTOR_GROUP_NAME]).exists()


def is_operational(user: User) -> bool:
    if not user.is_authenticated:
        return False
    return user.groups.filter(name=OPERATIONAL_GROUP_NAME).exists()


def log_user_status_change(target: User, changed_by: User, activated: bool) -> None:
    action = UserStatusLog.ACTION_ACTIVATE if activated else UserStatusLog.ACTION_DEACTIVATE
    UserStatusLog.objects.create(
        target_user=target,
        changed_by=changed_by,
        action=action,
    )
