from django.db import models
from accounts.models import CASUser
from organizations.models import Organization

class Document(models.Model):
    TYPE_CHOICES = [
        ('constitution', 'Constitution'),
        ('proposal', 'Proposal'),
        ('minutes', 'Minutes of Meeting'),
        ('report', 'Report'),
        ('financial', 'Financial Document'),
        ('others', 'Others'),
    ]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True)
    doc_type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='documents/')
    uploaded_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True)
    is_public = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.doc_type})"

    class Meta:
        ordering = ['-uploaded_at']
