from django.contrib import admin
from .models import Campaign, Inquiry


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'category', 'city', 'mode', 'published', 'created_at')
    list_filter = ('category', 'mode', 'published')
    search_fields = ('business_name', 'city')
    readonly_fields = ('slug', 'created_at')


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'email', 'campaign', 'created_at')
    search_fields = ('customer_name', 'email', 'campaign__business_name')
