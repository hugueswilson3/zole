from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.http import HttpResponseForbidden
from django.views.generic import ListView, View, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import PasswordChangeView
from produition.models import CustomUser
from produition.Forms.forms_user_management import (
    UserAdminCreationForm, 
    UserPermissionsForm,
    UserProfileForm
)

class SuperUserRequiredMixin(UserPassesTestMixin):
    """Mixin to restrict access to superusers only."""
    def test_func(self):
        return self.request.user.is_superuser

    def handle_no_permission(self):
        messages.error(self.request, "Vous n'avez pas les droits nécessaires pour accéder à cette page.")
        return redirect('tableau_de_bord')

class UserListView(LoginRequiredMixin, SuperUserRequiredMixin, ListView):
    """View to list all users for the admin."""
    model = CustomUser
    template_name = 'Admin/users/list.html'
    context_object_name = 'users'
    paginate_by = 20

    def get_queryset(self):
        # Exclude the current user from the list if desired, or keep all
        return CustomUser.objects.all().order_by('-date_joined')

class UserToggleStatusView(LoginRequiredMixin, SuperUserRequiredMixin, View):
    """View to toggle user active status."""
    def post(self, request, pk):
        user = get_object_or_404(CustomUser, pk=pk)
        if user == request.user:
            messages.warning(request, "Vous ne pouvez pas désactiver votre propre compte.")
        else:
            user.is_active = not user.is_active
            user.save()
            status = "activé" if user.is_active else "désactivé"
            messages.success(request, f"Le compte de {user.email} a été {status}.")
        return redirect('user_list')

class UserCreateView(LoginRequiredMixin, SuperUserRequiredMixin, CreateView):
    """View to create a new administrative user."""
    model = CustomUser
    form_class = UserAdminCreationForm
    template_name = 'Admin/users/create.html'
    success_url = reverse_lazy('user_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"L'utilisateur {self.object.email} a été créé avec succès.")
        return response

class UserAccessManagementView(LoginRequiredMixin, SuperUserRequiredMixin, UpdateView):
    """View to manage user groups and permissions (page access)."""
    model = CustomUser
    form_class = UserPermissionsForm
    template_name = 'Admin/users/access.html'
    success_url = reverse_lazy('user_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Les accès de {self.object.email} ont été mis à jour.")
        return response

class UserProfileView(LoginRequiredMixin, UpdateView):
    """View for self profile management."""
    model = CustomUser
    form_class = UserProfileForm
    template_name = 'Admin/users/profile.html'
    success_url = reverse_lazy('user_profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Votre profil a été mis à jour avec succès.")
        return super().form_valid(form)

class UserSettingsView(LoginRequiredMixin, PasswordChangeView):
    """View for account settings (password change)."""
    template_name = 'Admin/users/settings.html'
    success_url = reverse_lazy('user_settings')

    def form_valid(self, form):
        messages.success(self.request, "Votre mot de passe a été modifié avec succès.")
        return super().form_valid(form)
