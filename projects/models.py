from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Sum


class Project(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    details = models.TextField()
    total_target = models.DecimalField(max_digits=12, decimal_places=2)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField()
    cover_image = models.ImageField(upload_to='project_covers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time")

    def total_raised(self):
        return self.donations.aggregate(Sum('amount'))['amount__sum'] or 0

    def progress_percent(self):
        if self.total_target == 0:
            return 0
        return min(int((self.total_raised() / self.total_target) * 100), 100)

    def backer_count(self):
        return self.donations.values('donor').distinct().count()

    def is_active(self):
        return self.start_time <= timezone.now() <= self.end_time

    def is_ended(self):
        return timezone.now() > self.end_time

    def __str__(self):
        return self.title
