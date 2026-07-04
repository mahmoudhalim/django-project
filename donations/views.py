from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.views import View
from projects.models import Project
from .forms import DonationForm


class DonationCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        if project.end_time < timezone.now():
            messages.error(request, "This campaign has ended and is no longer accepting donations.")
            return redirect('projects:project_detail', pk=pk)

        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user
            donation.project = project
            donation.save()
            messages.success(request, f"Thank you! Your donation of ${donation.amount} has been received.")
        else:
            for error in form.errors.values():
                messages.error(request, error)

        return redirect('projects:project_detail', pk=pk)
