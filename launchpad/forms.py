from django import forms
from .models import Campaign, Inquiry


class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = ['business_name', 'category', 'city', 'audience', 'description', 'offer', 'whatsapp', 'mode']
        labels = {
            'business_name': 'Business name',
            'category': 'Industry',
            'city': 'City / market',
            'audience': 'Who are the target customers?',
            'description': 'Tell us about products, services and real facts',
            'offer': 'Special offer (only if genuine)',
            'whatsapp': 'Business contact number (optional)',
            'mode': 'Generate using',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'What do you sell? Prices? How do customers order?'}),
            'offer': forms.TextInput(attrs={'placeholder': 'e.g., Weekend cupcake box for Rs. 1,200'}),
            'whatsapp': forms.TextInput(attrs={'placeholder': 'e.g., +923001234567'}),
        }


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ['customer_name', 'email', 'message']
        widgets = {'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us what you need...'})}
