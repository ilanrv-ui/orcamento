from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import Account, CostCenter


class BudgetVersion(models.Model):
    name = models.CharField(max_length=255)
    year = models.PositiveIntegerField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-year", "name"]
        unique_together = ("name", "year")

    def __str__(self) -> str:
        return f"{self.name} ({self.year})"


class BudgetLine(models.Model):
    version = models.ForeignKey(BudgetVersion, on_delete=models.CASCADE, related_name="lines")
    cost_center = models.ForeignKey(CostCenter, on_delete=models.PROTECT)
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    year = models.PositiveIntegerField()
    month = models.PositiveSmallIntegerField()
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["year", "month", "cost_center__code", "account__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["version", "cost_center", "account", "year", "month"],
                name="unique_budget_line",
            )
        ]

    def __str__(self) -> str:
        return f"{self.version} - {self.cost_center}/{self.account} ({self.year}-{self.month:02d})"
