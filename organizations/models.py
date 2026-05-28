from django.db import models
from accounts.models import CASUser


class Organization(models.Model):
    name = models.CharField(max_length=200, unique=True)  # UNIQUE name
    abbreviation = models.CharField(max_length=20, blank=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='org_logos/', blank=True, null=True)
    constitution = models.FileField(upload_to='org_constitutions/', blank=True, null=True)
    founded_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    president_account = models.OneToOneField(
        CASUser, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='president_of', help_text='Auto-generated president login account'
    )
    president_username = models.CharField(max_length=100, blank=True, help_text='Generated username for president')
    president_plain_password = models.CharField(max_length=100, blank=True, help_text='Temporary plain-text password shown once')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def get_active_members(self):
        return self.membership_set.filter(is_active=True)

    def get_officers(self):
        return self.membership_set.filter(is_active=True, role__in=['president', 'vice_president', 'secretary', 'treasurer', 'auditor', 'pio'])


class Membership(models.Model):
    ROLE_CHOICES = [
        ('member', 'Member'),
        ('president', 'President'),
        ('vice_president', 'Vice President'),
        ('secretary', 'Secretary'),
        ('treasurer', 'Treasurer'),
        ('auditor', 'Auditor'),
        ('pio', 'Public Information Officer'),
        ('adviser', 'Adviser'),
    ]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    user = models.ForeignKey(CASUser, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='member')
    is_active = models.BooleanField(default=True)
    date_joined = models.DateField(auto_now_add=True)
    date_left = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ('organization', 'user')

    def __str__(self):
        return f"{self.user} - {self.organization} ({self.role})"
