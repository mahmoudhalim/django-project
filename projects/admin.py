from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'total_target', 'start_time', 'end_time', 'created_at']
    list_filter = ['start_time', 'end_time']
    search_fields = ['title', 'owner__email']
