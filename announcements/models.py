from django.db import models
from accounts.models import CASUser
from organizations.models import Organization

class Announcement(models.Model):
    AUDIENCE_CHOICES = [
        ('all', 'All CAS Students'),
        ('org', 'Organization Only'),
    ]
    title = models.CharField(max_length=200)
    content = models.TextField()
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True)
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default='all')
    posted_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-is_pinned', '-created_at']
