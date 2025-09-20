from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("users/", views.UserManagementView.as_view(), name="user_list"),
    path("users/<int:pk>/toggle/", views.UserToggleActiveView.as_view(), name="user_toggle"),
    path("users/<int:pk>/role/", views.UserRoleUpdateView.as_view(), name="user_role"),
    path("users/<int:pk>/delete/", views.UserDeleteView.as_view(), name="user_delete"),
    path("cost-centers/", views.CostCenterListView.as_view(), name="costcenter_list"),
    path("cost-centers/add/", views.CostCenterCreateView.as_view(), name="costcenter_create"),
    path("cost-centers/<int:pk>/edit/", views.CostCenterUpdateView.as_view(), name="costcenter_update"),
    path("accounts/", views.AccountListView.as_view(), name="account_list"),
    path("accounts/add/", views.AccountCreateView.as_view(), name="account_create"),
    path("accounts/<int:pk>/edit/", views.AccountUpdateView.as_view(), name="account_update"),
    path("import/expenses/", views.ExpenseImportView.as_view(), name="expense_import"),
    path("import/expenses/confirm/", views.ExpenseImportConfirmView.as_view(), name="expense_import_confirm"),
]
