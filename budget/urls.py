from django.urls import path

from . import views

app_name = "budget"

urlpatterns = [
    path("versions/", views.BudgetVersionListView.as_view(), name="version_list"),
    path("versions/add/", views.BudgetVersionCreateView.as_view(), name="version_create"),
    path("versions/<int:pk>/", views.BudgetVersionDetailView.as_view(), name="version_detail"),
    path("versions/<int:pk>/edit/", views.BudgetMatrixView.as_view(), name="version_edit"),
    path("versions/<int:pk>/import/", views.BudgetCSVImportView.as_view(), name="version_import"),
    path("versions/<int:pk>/export/", views.BudgetCSVExportView.as_view(), name="version_export"),
]
