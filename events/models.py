from django.db import models
from accounts.models import CASUser
from organizations.models import Organization

class Event(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True)
    proposed_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    event_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    time_start = models.TimeField(null=True, blank=True)
    time_end = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=200)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    expected_participants = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_feedback = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_events')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        org_name = self.organization.name if self.organization else "CAS General"
        return f"{self.title} - {org_name}"

    class Meta:
        ordering = ['-created_at']


class EventAttachment(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='event_attachments/')
    label = models.CharField(max_length=100, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)


class EventAttendance(models.Model):
    """Attendance sheet uploaded by admin (docx or pdf) for an event."""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='attendance_files')
    file = models.FileField(upload_to='event_attendance/')
    label = models.CharField(max_length=200, blank=True)
    uploaded_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attendance: {self.event.title} ({self.uploaded_at.date()})"

    def is_pdf(self):
        return self.file.name.lower().endswith('.pdf')

    def is_docx(self):
        return self.file.name.lower().endswith('.docx')
