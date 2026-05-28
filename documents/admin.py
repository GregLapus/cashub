from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'doc_type', 'organization', 'uploaded_by', 'is_public', 'uploaded_at')
    list_filter = ('doc_type', 'is_public', 'organization')
