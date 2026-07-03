from django.db.models import Sum
from django.utils import timezone
from django.views.generic import TemplateView
from projects.models import Project
from donations.models import Donation


class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured'] = Project.objects.order_by('-created_at')[:6]
        total_raised = Donation.objects.aggregate(total=Sum('amount'))['total'] or 0
        context['total_raised'] = total_raised
        context['active_campaigns'] = Project.objects.filter(end_time__gt=timezone.now()).count()
        context['total_backers'] = Donation.objects.values('donor').distinct().count()
        return context
