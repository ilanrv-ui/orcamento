from django import forms

from budget.models import BudgetVersion
from core.models import Account, CostCenter


class BudgetVsActualFilterForm(forms.Form):
    version = forms.ModelChoiceField(
        queryset=BudgetVersion.objects.none(),
        required=False,
        empty_label="Todas as versoes",
    )
    year = forms.ChoiceField(required=False)
    cost_center = forms.ModelChoiceField(
        queryset=CostCenter.objects.none(),
        required=False,
        empty_label="Todos os centros",
    )
    account = forms.ModelChoiceField(
        queryset=Account.objects.none(),
        required=False,
        empty_label="Todas as contas",
    )

    def __init__(self, *args, year_choices=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["version"].queryset = BudgetVersion.objects.order_by("-year", "name")
        self.fields["cost_center"].queryset = CostCenter.objects.order_by("code")
        self.fields["account"].queryset = Account.objects.order_by("code")
        if year_choices:
            self.fields["year"].choices = [(str(year), str(year)) for year in year_choices]
            self.fields["year"].initial = str(year_choices[0])
        else:
            self.fields["year"].choices = []
            self.fields["year"].widget.attrs["disabled"] = True
