import csv
import io
from decimal import Decimal, InvalidOperation
from typing import Any, Dict

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, TemplateView

from core.models import Account, CostCenter
from core.utils import is_admin, is_operator

from .forms import BudgetCSVUploadForm, BudgetMatrixForm, BudgetVersionForm
from .models import BudgetLine, BudgetVersion


class BudgetAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self) -> bool:
        return is_operator(self.request.user)

    def handle_no_permission(self) -> HttpResponse:
        messages.error(self.request, "Acesso restrito.")
        return redirect("core:dashboard")


class BudgetAdminMixin(BudgetAccessMixin):
    def test_func(self) -> bool:
        # Admins e gestores de orcamento podem alterar orcamentos
        return is_admin(self.request.user) or is_operator(self.request.user)


class BudgetVersionListView(BudgetAccessMixin, ListView):
    model = BudgetVersion
    template_name = "budget/version_list.html"
    paginate_by = 20

    def get_queryset(self):
        return BudgetVersion.objects.select_related("created_by")


class BudgetVersionCreateView(BudgetAdminMixin, CreateView):
    model = BudgetVersion
    form_class = BudgetVersionForm
    template_name = "budget/version_form.html"
    success_url = reverse_lazy("budget:version_list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Versao de orcamento criada.")
        return super().form_valid(form)


class BudgetVersionDetailView(BudgetAccessMixin, TemplateView):
    template_name = "budget/version_detail.html"

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        self.version = get_object_or_404(BudgetVersion, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        lines = (
            self.version.lines.select_related("cost_center", "account")
            .order_by("cost_center__code", "account__code", "month")
        )
        context.update(
            {
                "version": self.version,
                "lines": lines,
            }
        )
        return context


class BudgetMatrixView(BudgetAdminMixin, TemplateView):
    template_name = "budget/version_edit.html"

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        self.version = get_object_or_404(BudgetVersion, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_selected_objects(self, request: HttpRequest):
        cc_id = request.GET.get("cost_center") or request.POST.get("cost_center")
        account_id = request.GET.get("account") or request.POST.get("account")
        cost_center = None
        account = None
        if cc_id:
            cost_center = CostCenter.objects.filter(pk=cc_id).first()
        if account_id:
            account = Account.objects.filter(pk=account_id).first()
        if not cost_center:
            cost_center = CostCenter.objects.filter(active=True).order_by("code").first()
        if not account:
            account = Account.objects.filter(active=True).order_by("code").first()
        return cost_center, account

    def get_initial_amounts(self, cost_center: CostCenter, account: Account) -> Dict[int, Decimal]:
        if not cost_center or not account:
            return {}
        existing = self.version.lines.filter(cost_center=cost_center, account=account)
        return {line.month: line.amount for line in existing}

    def get_form(self, request: HttpRequest) -> BudgetMatrixForm:
        cost_center, account = self.get_selected_objects(request)
        initial_amounts = self.get_initial_amounts(cost_center, account)
        initial_data = {}
        if cost_center:
            initial_data["cost_center"] = cost_center.id
        if account:
            initial_data["account"] = account.id
        form = BudgetMatrixForm(
            request.POST or None,
            initial=initial_data,
            initial_amounts=initial_amounts,
        )
        return form

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        form = kwargs.get("form") or self.get_form(self.request)
        context.update(
            {
                "version": self.version,
                "form": form,
            }
        )
        return context

    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        form = self.get_form(request)
        if not form.is_valid():
            messages.error(request, "Corrija os erros abaixo.")
            return self.render_to_response(self.get_context_data(form=form))
        cost_center = form.cleaned_data["cost_center"]
        account = form.cleaned_data["account"]
        updated = 0
        removed = 0
        with transaction.atomic():
            for month in range(1, 13):
                amount = form.cleaned_data.get(f"amount_{month}")
                line, created = BudgetLine.objects.get_or_create(
                    version=self.version,
                    cost_center=cost_center,
                    account=account,
                    year=self.version.year,
                    month=month,
                    defaults={"amount": Decimal("0")},
                )
                if amount is None or amount == Decimal("0"):
                    if line.pk:
                        line.delete()
                        removed += 1
                    continue
                line.amount = amount
                line.save(update_fields=["amount"])
                updated += 1
        messages.success(
            request,
            f"Linhas atualizadas: {updated}. Removidas: {removed}.",
        )
        params = f"?cost_center={cost_center.id}&account={account.id}"
        return redirect(reverse("budget:version_edit", args=[self.version.pk]) + params)


class BudgetCSVImportView(BudgetAdminMixin, TemplateView):
    template_name = "budget/version_import.html"

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        self.version = get_object_or_404(BudgetVersion, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "version": self.version,
                "form": kwargs.get("form") or BudgetCSVUploadForm(),
                "errors": kwargs.get("errors", []),
                "upserted": kwargs.get("upserted"),
                "removed": kwargs.get("removed"),
            }
        )
        return context

    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        form = BudgetCSVUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(request, "Envie um arquivo valido.")
            return self.render_to_response(self.get_context_data(form=form))
        uploaded = form.cleaned_data["file"]
        try:
            decoded = uploaded.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            messages.error(request, "Nao foi possivel ler o arquivo como UTF-8.")
            return self.render_to_response(self.get_context_data(form=form))
        reader = csv.DictReader(io.StringIO(decoded))
        required_cols = {"cost_center_code", "account_code", "month", "amount"}
        if not required_cols.issubset(reader.fieldnames or {}):
            messages.error(request, "Colunas esperadas: cost_center_code, account_code, month, amount.")
            return self.render_to_response(self.get_context_data(form=form))
        errors = []
        upserted = 0
        removed = 0
        cost_centers = {cc.code: cc for cc in CostCenter.objects.all()}
        accounts = {acc.code: acc for acc in Account.objects.all()}
        with transaction.atomic():
            for idx, row in enumerate(reader, start=2):
                cc_code = (row.get("cost_center_code") or "").strip()
                account_code = (row.get("account_code") or "").strip()
                month_value = (row.get("month") or "").strip()
                amount_value = (row.get("amount") or "").strip()
                cc = cost_centers.get(cc_code)
                if not cc:
                    errors.append(f"Linha {idx}: centro de custo {cc_code} nao encontrado.")
                    continue
                account = accounts.get(account_code)
                if not account:
                    errors.append(f"Linha {idx}: conta {account_code} nao encontrada.")
                    continue
                try:
                    month_int = int(month_value)
                    if month_int < 1 or month_int > 12:
                        raise ValueError
                except ValueError:
                    errors.append(f"Linha {idx}: mes invalido {month_value}.")
                    continue
                try:
                    amount = Decimal(amount_value or "0")
                except InvalidOperation:
                    errors.append(f"Linha {idx}: valor invalido {amount_value}.")
                    continue
                line, created = BudgetLine.objects.get_or_create(
                    version=self.version,
                    cost_center=cc,
                    account=account,
                    year=self.version.year,
                    month=month_int,
                    defaults={"amount": amount},
                )
                if amount == Decimal("0"):
                    if line.pk:
                        line.delete()
                        removed += 1
                    continue
                line.amount = amount
                line.save(update_fields=["amount"])
                upserted += 1
        if errors:
            messages.warning(request, "Importacao concluida com avisos. Veja detalhes abaixo.")
        else:
            messages.success(request, "Importacao concluida com sucesso.")
        return self.render_to_response(
            self.get_context_data(
                form=BudgetCSVUploadForm(),
                errors=errors,
                upserted=upserted,
                removed=removed,
            )
        )


class BudgetCSVExportView(BudgetAccessMixin, View):
    def get(self, request: HttpRequest, pk: int, *args: Any, **kwargs: Any) -> HttpResponse:
        version = get_object_or_404(BudgetVersion, pk=pk)
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f"attachment; filename=budget_{version.year}_{version.name}.csv"
        writer = csv.writer(response)
        writer.writerow(["cost_center_code", "account_code", "month", "amount"])
        for line in version.lines.select_related("cost_center", "account"):
            writer.writerow([
                line.cost_center.code,
                line.account.code,
                line.month,
                format(line.amount, "f"),
            ])
        return response


