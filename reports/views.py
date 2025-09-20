from decimal import Decimal
from typing import Any, Dict, List

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views.generic import TemplateView

from budget.models import BudgetLine, BudgetVersion
from core.models import ActualExpense
from core.utils import is_operator, is_operational

from .forms import BudgetVsActualFilterForm


class ReportAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self) -> bool:
        return is_operator(self.request.user) or is_operational(self.request.user)

    def handle_no_permission(self) -> HttpResponse:
        messages.error(self.request, "Acesso restrito a operadores.")
        return redirect("core:dashboard")


class BudgetVsActualReportView(ReportAccessMixin, TemplateView):
    template_name = "reports/budget_vs_actual.html"

    def get_year_options(self) -> List[int]:
        version_years = set(BudgetVersion.objects.values_list("year", flat=True))
        actual_years = {dt.year for dt in ActualExpense.objects.dates("date", "year")}
        combined = sorted(version_years.union(actual_years), reverse=True)
        if not combined:
            combined = [timezone.now().year]
        return combined

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        context = super().get_context_data(**kwargs)
        year_options = self.get_year_options()
        form = BudgetVsActualFilterForm(self.request.GET or None, year_choices=year_options)
        if not form.is_valid():
            form = BudgetVsActualFilterForm(year_choices=year_options)
        cleaned = form.cleaned_data
        version = cleaned.get("version")
        year = cleaned.get("year")
        if version and not year:
            year = str(version.year)
        if not year:
            year = str(year_options[0])
        selected_year = int(year)
        cost_center = cleaned.get("cost_center")
        account = cleaned.get("account")

        budget_summary = self.get_budget_data(version, selected_year, cost_center, account)
        actual_summary = self.get_actual_data(selected_year, cost_center, account)
        table_rows, totals = self.build_rows(budget_summary, actual_summary)
        context.update(
            {
                "form": form,
                "rows": table_rows,
                "totals": totals,
                "chart_budget": [float(budget_summary.get(month, Decimal("0"))) for month in range(1, 13)],
                "chart_actual": [float(actual_summary.get(month, Decimal("0"))) for month in range(1, 13)],
                "chart_labels": ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
                "selected_year": selected_year,
                "selected_version": version,
            }
        )
        return context

    def get_budget_data(self, version, year: int, cost_center, account) -> Dict[int, Decimal]:
        queryset = BudgetLine.objects.filter(year=year)
        if version:
            queryset = queryset.filter(version=version)
        if cost_center:
            queryset = queryset.filter(cost_center=cost_center)
        if account:
            queryset = queryset.filter(account=account)
        aggregates = queryset.values("month").annotate(total=Sum("amount"))
        return {row["month"]: row["total"] for row in aggregates}

    def get_actual_data(self, year: int, cost_center, account) -> Dict[int, Decimal]:
        queryset = ActualExpense.objects.filter(date__year=year)
        if cost_center:
            queryset = queryset.filter(cost_center=cost_center)
        if account:
            queryset = queryset.filter(account=account)
        aggregates = queryset.values("date__month").annotate(total=Sum("amount"))
        return {row["date__month"]: row["total"] for row in aggregates}

    def build_rows(self, budget: Dict[int, Decimal], actual: Dict[int, Decimal]):
        rows = []
        total_budget = Decimal("0")
        total_actual = Decimal("0")
        for month in range(1, 13):
            budget_value = budget.get(month, Decimal("0")) or Decimal("0")
            actual_value = actual.get(month, Decimal("0")) or Decimal("0")
            variance = actual_value - budget_value
            variance_percent = None
            if budget_value != 0:
                variance_percent = (variance / budget_value) * Decimal("100")
            rows.append(
                {
                    "month": month,
                    "budget": budget_value,
                    "actual": actual_value,
                    "variance": variance,
                    "variance_percent": variance_percent,
                }
            )
            total_budget += budget_value
            total_actual += actual_value
        total_variance = total_actual - total_budget
        total_variance_percent = None
        if total_budget != 0:
            total_variance_percent = (total_variance / total_budget) * Decimal("100")
        totals = {
            "budget": total_budget,
            "actual": total_actual,
            "variance": total_variance,
            "variance_percent": total_variance_percent,
        }
        return rows, totals

