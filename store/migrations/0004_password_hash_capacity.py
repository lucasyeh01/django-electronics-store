from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("store", "0003_auto_20250619_2144")]
    operations = [
        migrations.AlterField(model_name=model, name="password",
                              field=models.CharField(max_length=128))
        for model in ("user", "admin")
    ]
