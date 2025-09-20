from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import Group

from .models import Account, CostCenter

User = get_user_model()

# Roles
ROLE_ADMIN = 'admin'
ROLE_MANAGER = 'gestor'
ROLE_OPERATIONAL = 'operacional'
# Legacy support
ROLE_OPERATOR = 'operator'

# Choices shown in UI (3 perfis)
ROLE_CHOICES = [
    (ROLE_ADMIN, 'Admin'),
    (ROLE_MANAGER, 'Gestor Orcamento'),
    (ROLE_OPERATIONAL, 'Operacional'),
]

DEFAULT_INITIAL_PASSWORD = 'orcamento123'


def ensure_default_groups() -> None:
    # Ensure legacy and new groups exist
    Group.objects.get_or_create(name='Admin')
    Group.objects.get_or_create(name='Operator')  # legado
    Group.objects.get_or_create(name='gestor_orcamento')
    Group.objects.get_or_create(name='operacional')


def assign_user_to_role(user: User, role: str) -> None:
    ensure_default_groups()
    admin_group = Group.objects.get(name='Admin')
    operator_group = Group.objects.get(name='Operator')
    gestor_group = Group.objects.get(name='gestor_orcamento')
    operacional_group = Group.objects.get(name='operacional')

    user.groups.clear()
    if role == ROLE_ADMIN:
        user.groups.add(admin_group)
    elif role == ROLE_MANAGER:
        user.groups.add(gestor_group)
    elif role == ROLE_OPERATIONAL:
        user.groups.add(operacional_group)
    else:  # fallback/legado
        user.groups.add(operator_group)


class CreateUserForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=False)
    last_name = forms.CharField(required=False)
    role = forms.ChoiceField(choices=ROLE_CHOICES, initial=ROLE_MANAGER)

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.generated_password = DEFAULT_INITIAL_PASSWORD

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if not email:
            raise forms.ValidationError('Informe um email valido.')
        return email

    def save(self, commit: bool = True) -> User:
        user = super().save(commit=False)
        role = self.cleaned_data.get('role', ROLE_MANAGER)
        user.username = self.cleaned_data.get('username')
        user.email = self.cleaned_data.get('email')
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        user.is_staff = role == ROLE_ADMIN
        user.is_superuser = False
        user.set_password(self.generated_password)
        if commit:
            user.save()
            assign_user_to_role(user, role)
        return user


class FirstAccessPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({
            'class': 'w-full border border-slate-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400',
            'autocomplete': 'current-password',
            'autofocus': True,
            'value': DEFAULT_INITIAL_PASSWORD,
        })
        for name in ['new_password1', 'new_password2']:
            self.fields[name].widget.attrs.update({
                'class': 'w-full border border-slate-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400',
                'autocomplete': 'new-password',
            })


class CostCenterForm(forms.ModelForm):
    class Meta:
        model = CostCenter
        fields = ['code', 'name', 'active', 'parent']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['parent'].queryset = CostCenter.objects.exclude(pk=self.instance.pk)


class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ['code', 'name', 'classification', 'active']


ALLOWED_IMPORT_EXTENSIONS = {'.csv', '.xlsx'}


class ExpenseImportUploadForm(forms.Form):
    file = forms.FileField()

    def clean_file(self):
        uploaded = self.cleaned_data['file']
        name = uploaded.name.lower()
        if not any(name.endswith(ext) for ext in ALLOWED_IMPORT_EXTENSIONS):
            raise forms.ValidationError('Use um arquivo CSV ou XLSX valido.')
        if uploaded.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Arquivo muito grande (maximo 5 MB).')
        return uploaded


class ExpenseImportConfirmForm(forms.Form):
    confirm_token = forms.CharField()

    def clean_confirm_token(self) -> str:
        value = self.cleaned_data['confirm_token']
        if not value:
            raise forms.ValidationError('Confirmacao invalida.')
        return value
