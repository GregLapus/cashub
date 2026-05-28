from django.contrib import admin
from .models import Election, ElectionPosition, Candidate, Vote

class PositionInline(admin.TabularInline):
    model = ElectionPosition
    extra = 1

@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'organization', 'status', 'start_date', 'end_date')
    list_filter = ('status', 'organization')
    inlines = [PositionInline]

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('user', 'position', 'vote_count')

admin.site.register(Vote)
