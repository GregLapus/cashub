from django.db import models
from accounts.models import CASUser
from organizations.models import Organization
from events.models import Event

class FinancialRecord(models.Model):
    TYPE_CHOICES = [
        ('budget', 'Budget'),
        ('expense', 'Expense'),
    ]
    CATEGORY_CHOICES = [
        ('contribution', 'Contribution'),
        ('donation', 'Donation'),
        ('sponsorship', 'Sponsorship'),
        ('membership_fee', 'Membership Fee'),
        ('venue', 'Venue'),
        ('supplies', 'Supplies'),
        ('food', 'Food & Refreshments'),
        ('transportation', 'Transportation'),
        ('printing', 'Printing'),
        ('others', 'Others'),
    ]
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True)
    event = models.ForeignKey(Event, on_delete=models.SET_NULL, null=True, blank=True)
    record_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='others')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    receipt = models.FileField(upload_to='receipts/', blank=True, null=True)
    logged_by = models.ForeignKey(CASUser, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        org_name = self.organization.name if self.organization else "CAS General"
        return f"{self.record_type.upper()} - {self.amount} ({org_name})"

    class Meta:
        ordering = ['-date']
