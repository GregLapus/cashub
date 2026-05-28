from django.contrib import admin
from .models import Announcement

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'posted_by', 'audience', 'is_pinned', 'is_active', 'created_at')
    list_filter = ('audience', 'is_pinned', 'is_active')
