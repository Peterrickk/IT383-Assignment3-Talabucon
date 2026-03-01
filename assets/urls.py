from django.urls import path
from .views import (
    DashboardView,
    AssetListView,
    AssetCreateView,
    AssetUpdateView,
    AssetDeleteView,
    SignUpView,
    MaintenanceLogListView,
    add_maintenance_log,
    export_assets_csv,
)

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('list/', AssetListView.as_view(), name='asset-list'),
    path('create/', AssetCreateView.as_view(), name='asset-create'),
    path('update/<int:pk>/', AssetUpdateView.as_view(), name='asset-update'),
    path('delete/<int:pk>/', AssetDeleteView.as_view(), name='asset-delete'),
    path('register/', SignUpView.as_view(), name='register'),
    path('assets/<int:asset_id>/add-maintenance-log/',
         add_maintenance_log, name='add-maintenance-log'),
    path('maintenance-logs/', MaintenanceLogListView.as_view(),
         name='view_maintenance_logs'),
    path('assets/export/', export_assets_csv, name='export-assets'),
]
