from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from django.views.generic import ListView, TemplateView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Sum, Count, F, Q
from django.http import HttpResponse

from .forms import CustomUserCreationForm, MaintenanceLogForm

from .models import Asset, MaintenanceLog
from .mixins import ManagerRequiredMixin

import csv

# TOPIC 5: Class-Based Views (CBVs) & TOPIC 4: Aggregation


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "assets/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Aggregation: Calculate total value of all assets
        total_cost = Asset.objects.aggregate(total=Sum('cost'))['total'] or 0
        context['total_asset_value'] = total_cost

        # Annotation/Count: Assets per type
        context['assets_by_type'] = Asset.objects.values(
            'asset_type').annotate(count=Count('id'))

        return context

# TOPIC 3: Optimize SQL Queries


class AssetListView(LoginRequiredMixin, ListView):
    model = Asset
    queryset = model.objects.select_related('assigned_to').all()
    template_name = "assets/asset_list.html"
    context_object_name = "assets"
    paginate_by = 5


class AssetCreateView(ManagerRequiredMixin, CreateView):
    model = Asset
    template_name = "assets/asset_form.html"
    fields = ['name', 'asset_type', 'cost', 'assigned_to']
    success_url = reverse_lazy('asset-list')

    def form_valid(self, form):
        print(f"Creating asset: {form.instance.name}")
        return super().form_valid(form)


class AssetUpdateView(ManagerRequiredMixin, UpdateView):
    model = Asset
    template_name = "assets/asset_form.html"
    fields = ['name', 'asset_type', 'cost', 'assigned_to']
    success_url = reverse_lazy('asset-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action'] = 'Edit'
        return context


class AssetDeleteView(ManagerRequiredMixin, DeleteView):
    model = Asset
    template_name = 'assets/asset_confirm_delete.html'
    success_url = reverse_lazy('asset-list')


class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/register.html'


def add_maintenance_log(request, asset_id):
    asset = get_object_or_404(Asset, id=asset_id)
    if request.method == 'POST':
        form = MaintenanceLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.asset = asset
            form.save()
            return redirect('asset-list')
    else:
        form = MaintenanceLogForm()
    return render(request, 'assets/add_maintenance.html', {'form': form, 'asset': asset})


class MaintenanceLogListView(LoginRequiredMixin, ListView):
    model = MaintenanceLog
    template_name = "assets/maintenance_log_list.html"
    context_object_name = "logs"
    paginate_by = 5

    def get_queryset(self):
        return MaintenanceLog.objects.select_related('asset').all()


@login_required
def export_assets_csv(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=403)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="asset_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Asset Name', 'Type', 'Cost', 'Assigned To'])

    for asset in Asset.objects.select_related('assigned_to').iterator():
        writer.writerow([
            asset.name,
            asset.get_asset_type_display(),
            asset.cost,
            asset.assigned_to.username if asset.assigned_to else 'Unassigned',
        ])

    return response
