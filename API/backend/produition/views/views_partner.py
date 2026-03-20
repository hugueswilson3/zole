from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy

from produition.models import Partner


class PartnerListView(LoginRequiredMixin, ListView):
    model = Partner
    template_name = 'Admin/Page_Backend/partner/list.html'
    context_object_name = 'partners'
    login_url = 'connexion'


class PartnerDetailView(LoginRequiredMixin, DetailView):
    model = Partner
    template_name = 'Admin/Page_Backend/partner/detail.html'
    context_object_name = 'partner'
    login_url = 'connexion'


class PartnerCreateView(LoginRequiredMixin, CreateView):
    model = Partner
    fields = ['name', 'slug', 'website', 'contact_name', 'contact_email', 'contact_phone', 'address', 'description', 'logo', 'is_active']
    template_name = 'Admin/Page_Backend/partner/form.html'
    login_url = 'connexion'
    success_url = reverse_lazy('partner_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['partner'] = None
        return context


class PartnerUpdateView(LoginRequiredMixin, UpdateView):
    model = Partner
    fields = ['name', 'slug', 'website', 'contact_name', 'contact_email', 'contact_phone', 'address', 'description', 'logo', 'is_active']
    template_name = 'Admin/Page_Backend/partner/form.html'
    context_object_name = 'partner'
    login_url = 'connexion'
    success_url = reverse_lazy('partner_list')
