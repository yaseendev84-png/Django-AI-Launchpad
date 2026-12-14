from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .agent_service import generate_campaign
from .forms import CampaignForm, InquiryForm
from .models import Campaign, Inquiry


SAMPLES = {
    'bakery': {
        'business_name': 'Sweet Crumbs Bakery', 'category': 'Bakery & Cakes',
        'city': 'Karachi', 'audience': 'Students, parents and birthday planners',
        'description': 'Custom birthday cakes starting from Rs. 2,500, handmade brownies and party cupcakes. Orders are taken through WhatsApp. Customers can discuss flavors before placing an order.',
        'offer': 'Cupcake party box: Rs. 1,200', 'whatsapp': '+923001234567',
    },
    'salon': {
        'business_name': 'Glow & Go Studio', 'category': 'Salon & Beauty',
        'city': 'Lahore', 'audience': 'Working professionals and college students',
        'description': 'Hair styling, event makeup, and basic skincare consultations by appointment. Customers can request available slots through the studio reception.',
        'offer': 'Complimentary hair consultation with a booked styling appointment', 'whatsapp': '+923001234567',
    },
    'academy': {
        'business_name': 'FutureSpark Academy', 'category': 'Education & Academy',
        'city': 'Islamabad', 'audience': 'Parents of learners aged 10 to 17',
        'description': 'Weekend beginner classes in Python programming, robotics basics and digital creativity. Students learn through guided hands-on projects.',
        'offer': 'Free orientation session for new students', 'whatsapp': '+923001234567',
    },
}


def dashboard(request):
    campaigns = Campaign.objects.all()[:16]
    return render(request, 'launchpad/dashboard.html', {
        'campaigns': campaigns,
        'campaign_count': Campaign.objects.count(),
        'inquiry_count': Inquiry.objects.count(),
        'published_count': Campaign.objects.filter(published=True).count(),
    })


def create_campaign(request):
    initial = SAMPLES.get(request.GET.get('sample', ''), {})
    if request.method == 'POST':
        form = CampaignForm(request.POST)
        if form.is_valid():
            instance = form.save(commit=False)
            details = {key: form.cleaned_data[key] for key in [
                'business_name', 'category', 'city', 'audience', 'description', 'offer', 'whatsapp'
            ]}
            try:
                kit, steps = generate_campaign(details, instance.mode)
            except Exception as error:
                # Keep entered business data if the online provider fails.
                form.add_error(None, f'Campaign generation failed: {error}')
            else:
                instance.campaign = kit
                instance.agent_steps = steps
                with transaction.atomic():
                    instance.save()
                messages.success(request, 'Your business campaign is ready. Review it before publishing.')
                return redirect('launchpad:detail', pk=instance.pk)
    else:
        form = CampaignForm(initial={**initial, 'mode': 'demo'})
    return render(request, 'launchpad/create.html', {'form': form, 'samples': SAMPLES})


def campaign_detail(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    return render(request, 'launchpad/detail.html', {'item': campaign, 'kit': campaign.campaign, 'inquiries': campaign.inquiries.all()[:12]})


@require_POST
def publish_campaign(request, pk):
    item = get_object_or_404(Campaign, pk=pk)
    confirmed = request.POST.get('confirmed') == 'yes'
    if not confirmed:
        messages.error(request, 'Review the text and confirm approval before changing visibility.')
    else:
        item.published = not item.published
        item.save(update_fields=['published'])
        messages.success(request, 'Page visibility updated for this local classroom demo.')
    return redirect('launchpad:detail', pk=pk)


def landing_page(request, slug):
    item = get_object_or_404(Campaign, slug=slug)
    return render(request, 'launchpad/landing.html', {
        'item': item, 'kit': item.campaign,
        'form': InquiryForm(), 'is_preview': not item.published,
    })


@require_POST
def submit_inquiry(request, slug):
    item = get_object_or_404(Campaign, slug=slug)
    form = InquiryForm(request.POST)
    if form.is_valid():
        inquiry = form.save(commit=False)
        inquiry.campaign = item
        inquiry.save()
        messages.success(request, 'Your sample inquiry was saved in the Django database.')
        return redirect('launchpad:preview', slug=item.slug)
    return render(request, 'launchpad/landing.html', {
        'item': item, 'kit': item.campaign, 'form': form,
        'is_preview': not item.published,
    }, status=400)
