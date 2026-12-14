import django.db.models.deletion
import launchpad.models
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Campaign',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('business_name', models.CharField(max_length=90)),
                ('category', models.CharField(max_length=35)),
                ('city', models.CharField(max_length=60)),
                ('audience', models.CharField(max_length=110)),
                ('description', models.TextField(max_length=1300)),
                ('offer', models.CharField(blank=True, max_length=200)),
                ('whatsapp', models.CharField(blank=True, max_length=25)),
                ('mode', models.CharField(choices=[('demo', 'Classroom Demo'), ('live', 'Live CrewAI')], default='demo', max_length=10)),
                ('campaign', models.JSONField(default=dict)),
                ('agent_steps', models.JSONField(default=dict)),
                ('slug', models.SlugField(default=launchpad.models.unique_slug, editable=False, max_length=20, unique=True)),
                ('published', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Inquiry',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('customer_name', models.CharField(max_length=80)),
                ('email', models.EmailField(max_length=254)),
                ('message', models.TextField(max_length=700)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('campaign', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='inquiries', to='launchpad.campaign')),
            ],
            options={'ordering': ['-created_at']},
        ),
    ]
