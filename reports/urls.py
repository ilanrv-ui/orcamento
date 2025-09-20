from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("budget-vs-actual/", views.BudgetVsActualReportView.as_view(), name="budget_vs_actual"),
]
