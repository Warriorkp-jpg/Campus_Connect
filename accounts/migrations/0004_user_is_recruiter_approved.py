from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0003_user_backlogs_user_branch_user_cgpa_user_roll_number"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="is_recruiter_approved",
            field=models.BooleanField(default=False),
        ),
    ]
