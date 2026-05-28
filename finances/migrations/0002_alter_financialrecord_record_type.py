from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('finances', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='financialrecord',
            name='record_type',
            field=models.CharField(
                choices=[('budget', 'Budget'), ('expense', 'Expense')],
                max_length=10
            ),
        ),
        migrations.RunSQL(
            sql="UPDATE finances_financialrecord SET record_type='budget' WHERE record_type='income';",
            reverse_sql="UPDATE finances_financialrecord SET record_type='income' WHERE record_type='budget';",
        ),
    ]
