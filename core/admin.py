from django.contrib import admin

from .models import Account, ActualExpense, CostCenter, ImportedFile, UserStatusLog


@admin.register(CostCenter)
class CostCenterAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "active", "parent")
    list_filter = ("active",)
    search_fields = ("code", "name")


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "classification", "active")
    list_filter = ("classification", "active")
    search_fields = ("code", "name")


@admin.register(ImportedFile)
class ImportedFileAdmin(admin.ModelAdmin):
    list_display = ("filename", "uploaded_by", "uploaded_at", "rows", "status")
    list_filter = ("status", "uploaded_at")
    search_fields = ("filename", "uploaded_by__username")
    date_hierarchy = "uploaded_at"


@admin.register(ActualExpense)
class ActualExpenseAdmin(admin.ModelAdmin):
    list_display = (
        "date",
        "cost_center",
        "account",
        "amount",
        "source_file",
    )
    list_filter = ("date", "cost_center", "account")
    search_fields = (
        "cost_center__code",
        "account__code",
        "memo",
        "document_no",
    )


@admin.register(UserStatusLog)
class UserStatusLogAdmin(admin.ModelAdmin):
    list_display = ("target_user", "action", "changed_by", "changed_at")
    list_filter = ("action", "changed_at")
    search_fields = (
        "target_user__username",
        "changed_by__username",
    )
    date_hierarchy = "changed_at"
