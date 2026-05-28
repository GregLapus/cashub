from django.contrib import admin
from .models import Event, EventAttachment

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'organization', 'event_date', 'status', 'proposed_by')
    list_filter = ('status', 'organization')
    search_fields = ('title', 'venue')
    readonly_fields = ('created_at', 'updated_at', 'reviewed_at')

admin.site.register(EventAttachment)
