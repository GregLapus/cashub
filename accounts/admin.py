from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CASUser, AuditLog

@admin.register(CASUser)
class CASUserAdmin(UserAdmin):
    list_display = ('student_id', 'full_name', 'program', 'year_level', 'role', 'is_active_student')
    list_filter = ('role', 'program', 'year_level', 'is_active_student')
    search_fields = ('student_id', 'full_name', 'username')
    fieldsets = UserAdmin.fieldsets + (
        ('CAS Info', {'fields': ('student_id', 'full_name', 'role', 'program', 'year_level', 'profile_picture', 'is_active_student', 'date_added')}),
    )
    readonly_fields = ('date_added',)

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'description', 'timestamp')
    list_filter = ('action',)
    readonly_fields = ('user', 'action', 'description', 'timestamp', 'ip_address')
