import uuid
from django.db import models


def unique_slug():
    return uuid.uuid4().hex[:12]


class Campaign(models.Model):
    business_name = models.CharField(max_length=90)
    category = models.CharField(max_length=35)
    city = models.CharField(max_length=60)
    audience = models.CharField(max_length=110)
    description = models.TextField(max_length=1300)
    offer = models.CharField(max_length=200, blank=True)
    whatsapp = models.CharField(max_length=25, blank=True)
    mode = models.CharField(max_length=10, choices=[('demo', 'Classroom Demo'), ('live', 'Live CrewAI')], default='demo')
    campaign = models.JSONField(default=dict)
    agent_steps = models.JSONField(default=dict)
    slug = models.SlugField(max_length=20, unique=True, default=unique_slug, editable=False)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.business_name} - {self.created_at:%d %b %Y}'

    class Meta:
        ordering = ['-created_at']


class Inquiry(models.Model):
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='inquiries')
    customer_name = models.CharField(max_length=80)
    email = models.EmailField()
    message = models.TextField(max_length=700)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.customer_name} - {self.campaign.business_name}'

    class Meta:
        ordering = ['-created_at']
