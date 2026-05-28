from django.contrib import admin
from .models import FinancialRecord

@admin.register(FinancialRecord)
class FinancialRecordAdmin(admin.ModelAdmin):
    list_display = ('organization', 'record_type', 'category', 'amount', 'date', 'logged_by')
    list_filter = ('record_type', 'category', 'organization')
