from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='casuser',
            name='role',
            field=models.CharField(
                choices=[('student', 'Student'), ('admin', 'Admin'), ('org_president', 'Organization President')],
                default='student',
                max_length=20,
            ),
        ),
        migrations.AlterField(
            model_name='auditlog',
            name='action',
            field=models.CharField(
                choices=[
                    ('add_student', 'Student Added'), ('edit_student', 'Student Edited'),
                    ('deactivate_student', 'Student Deactivated'), ('approve_event', 'Event Approved'),
                    ('reject_event', 'Event Rejected'), ('add_member', 'Member Added'),
                    ('remove_member', 'Member Removed'), ('finance_update', 'Finance Updated'),
                    ('document_upload', 'Document Uploaded'), ('login', 'User Login'),
                    ('create_org', 'Organization Created'), ('delete_org', 'Organization Deleted'),
                    ('register', 'Student Registered'), ('approve_document', 'Document Approved'),
                    ('reject_document', 'Document Rejected'),
                ],
                max_length=50,
            ),
        ),
    ]
