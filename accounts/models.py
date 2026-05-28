from django.contrib.auth.models import AbstractUser
from django.db import models

PROGRAM_CHOICES = [
    ('BSIT', 'Bachelor of Science in Information Technology'),
    ('BSCS', 'Bachelor of Science in Computer Science'),
]

YEAR_LEVEL_CHOICES = [
    (1, '1st Year'),
    (2, '2nd Year'),
    (3, '3rd Year'),
    (4, '4th Year'),
]

class CASUser(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('admin', 'Admin'),
        ('org_president', 'Organization President'),
    ]

    student_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    full_name = models.CharField(max_length=200, blank=True)
    year_level = models.IntegerField(choices=YEAR_LEVEL_CHOICES, default=1, null=True, blank=True)
    program = models.CharField(max_length=10, choices=PROGRAM_CHOICES, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_active_student = models.BooleanField(default=True)
    date_added = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return f"{self.full_name or self.get_full_name()} ({self.student_id or self.username})"

    def get_display_name(self):
        return self.full_name or self.get_full_name() or self.username

    def get_program_display_name(self):
        for code, name in PROGRAM_CHOICES:
            if code == self.program:
                return name
        return self.program

    def get_year_display_name(self):
        for val, label in YEAR_LEVEL_CHOICES:
            if val == self.year_level:
                return label
        return str(self.year_level) if self.year_level else ''

    def is_org_president(self):
        return self.role == 'org_president'

    class Meta:
        verbose_name = 'CAS User'
        verbose_name_plural = 'CAS Users'


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('add_student', 'Student Added'),
        ('edit_student', 'Student Edited'),
        ('deactivate_student', 'Student Deactivated'),
        ('approve_event', 'Event Approved'),
        ('reject_event', 'Event Rejected'),
        ('add_member', 'Member Added'),
        ('remove_member', 'Member Removed'),
        ('finance_update', 'Finance Updated'),
        ('document_upload', 'Document Uploaded'),
        ('login', 'User Login'),
        ('create_org', 'Organization Created'),
        ('delete_org', 'Organization Deleted'),
        ('register', 'Student Registered'),
        ('approve_document', 'Document Approved'),
        ('reject_document', 'Document Rejected'),
    ]
    user = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"{self.user} - {self.action} at {self.timestamp}"

    class Meta:
        ordering = ['-timestamp']
