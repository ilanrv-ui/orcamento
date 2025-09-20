import secrets
from datetime import date
from decimal import Decimal
from typing import Any, Dict

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import PasswordChangeView
from django.core.mail import send_mail
from django.db import IntegrityError, transaction, models
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, FormView, ListView, TemplateView, UpdateView, View
from django.contrib.auth.views import LoginView as DjangoLoginView

from .forms import (
    AccountForm,
    CostCenterForm,
    ExpenseImportConfirmForm,
    ExpenseImportUploadForm,
    CreateUserForm,
    FirstAccessPasswordChangeForm,
    assign_user_to_role,
    ensure_default_groups,
    ROLE_ADMIN,
    ROLE_OPERATOR,
)
from .models import Account, ActualExpense, CostCenter, ImportedFile
from .services.importers import (
    ExpenseImportError,
    normalize_dataframe,
    parse_dataframe,
    read_expense_file,
    validate_rows,
)
from .utils import ADMIN_GROUP_NAME, log_user_status_change, is_admin, is_operator

User = get_user_model()
IMPORT_SESSION_KEY = "core_expense_import"


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self) -> bool:
        return is_admin(self.request.user)

    def handle_no_permission(self) -> HttpResponse:
        messages.error(self.request, "Acesso restrito para administradores.")
        return redirect("core:dashboard")


class OperatorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self) -> bool:
        return is_operator(self.request.user)

    def handle_no_permission(self) -> HttpResponse:
        messages.error(self.request, "Voce nao possui permissao para importar dados.")
        return redirect("core:dashboard")


class ForcePasswordChangeLoginView(DjangoLoginView):
    template_name = 'registration/login.html'

    def get_success_url(self):
        profile = getattr(self.request.user, 'profile', None)
        if profile and profile.must_change_password:
            return reverse('password_change')
        return super().get_success_url()


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "cost_center_count": CostCenter.objects.count(),
                "account_count": Account.objects.count(),
                "imported_files": ImportedFile.objects.select_related("uploaded_by")[:5],
                "total_expenses": ActualExpense.objects.count(),
            }
        )
        return context


class UserManagementView(AdminRequiredMixin, TemplateView):
    template_name = "core/user_list.html"

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        ensure_default_groups()
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "users": User.objects.order_by("username"),
                "form": kwargs.get("form", CreateUserForm()),
                "admin_group": ADMIN_GROUP_NAME,
            }
        )
        return context

    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        form = CreateUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            profile = getattr(user, 'profile', None)
            if profile:
                profile.must_change_password = True
                profile.save(update_fields=['must_change_password'])
            login_url = request.build_absolute_uri(reverse('login'))
            login_url = f"{login_url}?next={reverse('password_change')}"
            message = (
                f"Ola {user.get_full_name() or user.username},\n\n"
                "Seu acesso ao sistema de Orcamento esta pronto. Utilize os dados abaixo para entrar e altere a senha no primeiro acesso.\n\n"
                f"Endereco: {login_url}\n"
                f"Usuario: {user.username}\n"
                f"Senha provisoria: {form.generated_password}\n\n"
                "Obrigado.\n"
            )
            if user.email:
                try:
                    send_mail(
                        subject='Acesso ao sistema de Orcamento',
                        message=message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[user.email],
                        fail_silently=False,
                    )
                    email_info = f"Email enviado para {user.email}."
                except Exception as exc:
                    email_info = f"Nao foi possivel enviar o email: {exc}"
            else:
                email_info = 'Usuario sem email cadastrado; informe manualmente a senha provisoria.'
            messages.success(
                request,
                f"Usuario {user.username} criado com sucesso. {email_info}"
            )
            return redirect('core:user_list')
        messages.error(request, 'Corrija os erros abaixo.')
        return self.render_to_response(self.get_context_data(form=form))


class UserToggleActiveView(AdminRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int, *args: Any, **kwargs: Any) -> HttpResponse:
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, "Voce nao pode alterar seu proprio status.")
            return redirect("core:user_list")
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        log_user_status_change(user, request.user, user.is_active)
        status_text = "ativado" if user.is_active else "desativado"
        messages.success(request, f"Usuario {user.username} {status_text}.")
        return redirect("core:user_list")


class CostCenterListView(AdminRequiredMixin, ListView):
    model = CostCenter
    template_name = "core/costcenter_list.html"
    paginate_by = 25

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q")
        if query:
            queryset = queryset.filter(models.Q(code__icontains=query) | models.Q(name__icontains=query))
        return queryset.select_related("parent")

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "")
        return context


class CostCenterCreateView(AdminRequiredMixin, CreateView):
    model = CostCenter
    form_class = CostCenterForm
    template_name = "core/costcenter_form.html"
    success_url = reverse_lazy("core:costcenter_list")

    def form_valid(self, form):
        messages.success(self.request, "Centro de custo criado.")
        return super().form_valid(form)


class CostCenterUpdateView(AdminRequiredMixin, UpdateView):
    model = CostCenter
    form_class = CostCenterForm
    template_name = "core/costcenter_form.html"
    success_url = reverse_lazy("core:costcenter_list")

    def form_valid(self, form):
        messages.success(self.request, "Centro de custo atualizado.")
        return super().form_valid(form)


class AccountListView(AdminRequiredMixin, ListView):
    model = Account
    template_name = "core/account_list.html"
    paginate_by = 25

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q")
        if query:
            queryset = queryset.filter(models.Q(code__icontains=query) | models.Q(name__icontains=query))
        return queryset

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "")
        return context


class AccountCreateView(AdminRequiredMixin, CreateView):
    model = Account
    form_class = AccountForm
    template_name = "core/account_form.html"
    success_url = reverse_lazy("core:account_list")

    def form_valid(self, form):
        messages.success(self.request, "Conta contabil criada.")
        return super().form_valid(form)


class AccountUpdateView(AdminRequiredMixin, UpdateView):
    model = Account
    form_class = AccountForm
    template_name = "core/account_form.html"
    success_url = reverse_lazy("core:account_list")

    def form_valid(self, form):
        messages.success(self.request, "Conta contabil atualizada.")
        return super().form_valid(form)


class ExpenseImportView(OperatorRequiredMixin, FormView):
    template_name = "core/expense_import.html"
    form_class = ExpenseImportUploadForm

    def form_valid(self, form):
        uploaded_file = form.cleaned_data["file"]
        try:
            dataframe = read_expense_file(uploaded_file)
            normalized = normalize_dataframe(dataframe)
            parsed_rows, parsing_errors = parse_dataframe(normalized)
            valid_rows, validation_errors = validate_rows(parsed_rows)
        except ExpenseImportError as exc:
            form.add_error("file", str(exc))
            return self.form_invalid(form)

        total_rows = len(parsed_rows)
        token = secrets.token_urlsafe(16)
        session_payload = {
            "token": token,
            "filename": uploaded_file.name,
            "total_rows": total_rows,
            "valid_rows": valid_rows,
            "errors": parsing_errors + validation_errors,
        }
        self.request.session[IMPORT_SESSION_KEY] = session_payload
        confirm_form = ExpenseImportConfirmForm(initial={"confirm_token": token})
        messages.info(
            self.request,
            "Analise a previa abaixo e confirme para gravar.",
        )
        context = self.get_context_data(form=form, preview=session_payload, confirm_form=confirm_form)
        return self.render_to_response(context)


class ExpenseImportConfirmView(OperatorRequiredMixin, View):
    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        session_payload = request.session.get(IMPORT_SESSION_KEY)
        if not session_payload:
            messages.error(request, "Nenhum arquivo em analise.")
            return redirect("core:expense_import")

        form = ExpenseImportConfirmForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Confirmacao invalida.")
            return redirect("core:expense_import")
        if form.cleaned_data["confirm_token"] != session_payload.get("token"):
            messages.error(request, "Token de confirmacao nao corresponde.")
            return redirect("core:expense_import")

        valid_rows = session_payload.get("valid_rows", [])
        if not valid_rows:
            messages.error(request, "Nenhum registro valido encontrado.")
            return redirect("core:expense_import")

        filename = session_payload["filename"]
        total_rows = session_payload["total_rows"]
        created_count = 0
        skipped = 0
        try:
            with transaction.atomic():
                imported_file = ImportedFile.objects.create(
                    filename=filename,
                    uploaded_by=request.user,
                    rows=total_rows,
                    status=ImportedFile.STATUS_VALIDATED,
                )
                cost_centers = {cc.id: cc for cc in CostCenter.objects.filter(id__in={row["cost_center_id"] for row in valid_rows})}
                accounts = {acc.id: acc for acc in Account.objects.filter(id__in={row["account_id"] for row in valid_rows})}
                for row in valid_rows:
                    cc = cost_centers.get(row["cost_center_id"])
                    account = accounts.get(row["account_id"])
                    if not cc or not account:
                        skipped += 1
                        continue
                    try:
                        ActualExpense.objects.create(
                            date=date.fromisoformat(row["date"]),
                            cost_center=cc,
                            account=account,
                            amount=Decimal(row["amount"]),
                            memo=row.get("memo", ""),
                            document_no=row.get("document_no", ""),
                            source_file=imported_file,
                            original_row_hash=row["row_hash"],
                        )
                        created_count += 1
                    except IntegrityError:
                        skipped += 1
                imported_file.status = ImportedFile.STATUS_PROCESSED
                if skipped:
                    imported_file.notes = f"{skipped} linhas ignoradas (duplicadas ou invalidas)."
                imported_file.save(update_fields=["status", "notes"])
        except Exception as exc:
            messages.error(request, f"Falha ao importar: {exc}")
            return redirect("core:expense_import")

        request.session.pop(IMPORT_SESSION_KEY, None)
        messages.success(
            request,
            f"Importacao concluida. {created_count} registros gravados, {skipped} ignorados.",
        )
        return redirect("core:expense_import")




class ForcePasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'registration/password_change_form.html'
    form_class = FirstAccessPasswordChangeForm
    success_url = reverse_lazy('password_change_done')

    def form_valid(self, form):
        response = super().form_valid(form)
        profile = getattr(self.request.user, 'profile', None)
        if profile:
            profile.must_change_password = False
            profile.save(update_fields=['must_change_password'])
        messages.success(self.request, 'Senha atualizada com sucesso.')
        return response


class UserRoleUpdateView(AdminRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int, *args: Any, **kwargs: Any) -> HttpResponse:
        user = get_object_or_404(User, pk=pk)
        role = request.POST.get('role', ROLE_OPERATOR)
        assign_user_to_role(user, role)
        user.is_staff = role == ROLE_ADMIN
        user.save(update_fields=['is_staff'])
        messages.success(request, f"Permissoes de {user.username} atualizadas.")
        return redirect('core:user_list')


class UserDeleteView(AdminRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int, *args: Any, **kwargs: Any) -> HttpResponse:
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, 'Voce nao pode excluir seu proprio usuario.')
            return redirect('core:user_list')
        username = user.username
        user.delete()
        messages.success(request, f"Usuario {username} removido permanentemente.")
        return redirect('core:user_list')
