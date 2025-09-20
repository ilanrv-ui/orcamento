from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class CostCenter(models.Model):
    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=255)
    active = models.BooleanField(default=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
    )

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Account(models.Model):
    EXPENSE = "exp"
    REVENUE = "rev"
    CLASS_CHOICES = [
        (EXPENSE, "Despesa"),
        (REVENUE, "Receita"),
    ]

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=255)
    classification = models.CharField(max_length=3, choices=CLASS_CHOICES)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class ImportedFile(models.Model):
    STATUS_PENDING = "pending"
    STATUS_VALIDATED = "validated"
    STATUS_PROCESSED = "processed"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pendente"),
        (STATUS_VALIDATED, "Validado"),
        (STATUS_PROCESSED, "Processado"),
        (STATUS_FAILED, "Falhou"),
    ]

    filename = models.CharField(max_length=255)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    uploaded_at = models.DateTimeField(default=timezone.now)
    rows = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self) -> str:
        return f"{self.filename} ({self.get_status_display()})"


class ActualExpense(models.Model):
    date = models.DateField()
    cost_center = models.ForeignKey(CostCenter, on_delete=models.PROTECT)
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    memo = models.CharField(max_length=255, blank=True)
    document_no = models.CharField(max_length=64, blank=True)
    source_file = models.ForeignKey(ImportedFile, on_delete=models.PROTECT, related_name="expenses")
    original_row_hash = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "cost_center__code", "account__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["source_file", "original_row_hash"],
                name="unique_expense_per_source_row",
            )
        ]

    def __str__(self) -> str:
        return f"{self.date} {self.cost_center} {self.account}"


class UserStatusLog(models.Model):
    ACTION_ACTIVATE = "activate"
    ACTION_DEACTIVATE = "deactivate"
    ACTION_CHOICES = [
        (ACTION_ACTIVATE, "Ativado"),
        (ACTION_DEACTIVATE, "Desativado"),
    ]

    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="status_change_logs",
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="performed_status_changes",
    )
    action = models.CharField(max_length=16, choices=ACTION_CHOICES)
    changed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-changed_at"]

    def __str__(self) -> str:
        return f"{self.target_user} {self.get_action_display()} por {self.changed_by}"


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    must_change_password = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Perfil de {self.user.username}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
