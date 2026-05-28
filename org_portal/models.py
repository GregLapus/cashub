from django.db import models
from accounts.models import CASUser
from organizations.models import Organization


class OrgDocument(models.Model):
    """Documents submitted by org president for admin approval."""
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    TYPE_CHOICES = [
        ('activity_proposal', 'Activity Proposal'),
        ('financial_report', 'Financial Report'),
        ('accomplishment_report', 'Accomplishment Report'),
        ('constitution', 'Constitution / By-laws'),
        ('minutes', 'Meeting Minutes'),
        ('other', 'Other'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='org_documents')
    submitted_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True, related_name='submitted_documents')
    title = models.CharField(max_length=200)
    doc_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default='activity_proposal')
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='org_documents/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_org_docs')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} — {self.organization} ({self.status})"

    class Meta:
        ordering = ['-submitted_at']
