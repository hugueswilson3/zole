from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect


class AdminView(LoginRequiredMixin, TemplateView):
    """Tableau de bord admin - accès réservé aux utilisateurs connectés."""
    template_name = 'Admin/Page_Backend/Tableaux_Bord.html'
    login_url = 'connexion'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return redirect('superuser_hub')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add user management info to context if needed
        return context
