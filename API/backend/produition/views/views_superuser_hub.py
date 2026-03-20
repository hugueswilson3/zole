from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from datetime import timedelta
from produition.models import CustomUser, Video, Message, PortfolioProject
from produition.views.views_user_management import SuperUserRequiredMixin

class SuperuserHubView(LoginRequiredMixin, SuperUserRequiredMixin, TemplateView):
    """Premium hub for the superuser with system-wide analytics."""
    template_name = 'Admin/superuser/hub.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # System Metrics
        context['total_users'] = CustomUser.objects.count()
        context['active_users'] = CustomUser.objects.filter(is_active=True).count()
        context['total_videos'] = Video.objects.count()
        context['published_videos'] = Video.objects.filter(status='published').count()
        context['total_messages'] = Message.objects.count()
        context['new_messages'] = Message.objects.filter(status='nouveau').count()
        context['total_projects'] = PortfolioProject.objects.count()

        # Recent Activity
        context['latest_users'] = CustomUser.objects.order_by('-date_joined')[:5]
        context['latest_messages'] = Message.objects.order_by('-created_at')[:5]
        
        # Chart Data (Mock for now, but structured)
        last_7_days = [(timezone.now() - timedelta(days=i)).strftime('%a') for i in range(6, -1, -1)]
        context['chart_labels'] = last_7_days
        context['chart_data'] = [12, 19, 3, 5, 2, 3, 7] # Sample engagement data
        
        return context
