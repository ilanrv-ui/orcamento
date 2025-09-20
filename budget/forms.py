from django import forms

from core.models import Account, CostCenter

from .models import BudgetVersion


class BudgetVersionForm(forms.ModelForm):
    class Meta:
        model = BudgetVersion
        fields = ["name", "year", "is_active"]


MONTH_FIELDS = [(month, f"Mes {month:02d}") for month in range(1, 13)]


class BudgetMatrixForm(forms.Form):
    cost_center = forms.ModelChoiceField(queryset=CostCenter.objects.filter(active=True))
    account = forms.ModelChoiceField(queryset=Account.objects.filter(active=True))

    def __init__(self, *args, **kwargs):
        initial_amounts = kwargs.pop("initial_amounts", {})
        super().__init__(*args, **kwargs)
        for month, label in MONTH_FIELDS:
            self.fields[f"amount_{month}"] = forms.DecimalField(
                required=False,
                max_digits=14,
                decimal_places=2,
                initial=initial_amounts.get(month),
                label=label,
            )


class BudgetCSVUploadForm(forms.Form):
    file = forms.FileField()

    def clean_file(self):
        uploaded = self.cleaned_data["file"]
        if not uploaded.name.lower().endswith(".csv"):
            raise forms.ValidationError("Envie um arquivo CSV.")
        return uploaded
