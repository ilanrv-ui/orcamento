from django.contrib import admin

from .models import BudgetLine, BudgetVersion


class BudgetLineInline(admin.TabularInline):
    model = BudgetLine
    extra = 0
    autocomplete_fields = ["cost_center", "account"]


@admin.register(BudgetVersion)
class BudgetVersionAdmin(admin.ModelAdmin):
    list_display = ("name", "year", "is_active", "created_by", "created_at")
    list_filter = ("year", "is_active")
    search_fields = ("name",)
    inlines = [BudgetLineInline]


@admin.register(BudgetLine)
class BudgetLineAdmin(admin.ModelAdmin):
    list_display = (
        "version",
        "cost_center",
        "account",
        "year",
        "month",
        "amount",
    )
    list_filter = ("version", "year", "month")
    search_fields = (
        "version__name",
        "cost_center__code",
        "account__code",
    )
    autocomplete_fields = ["version", "cost_center", "account"]
