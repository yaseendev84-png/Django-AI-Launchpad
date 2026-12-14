from django.test import TestCase
from django.urls import reverse
from .agent_service import demo_campaign
from .models import Campaign, Inquiry


class LaunchpadTests(TestCase):
    def setUp(self):
        self.details = {
            'business_name': 'Sweet Crumbs Bakery', 'category': 'Bakery & Cakes',
            'city': 'Karachi', 'audience': 'Parents and students',
            'description': 'Birthday cakes and brownies by advance order.',
            'offer': 'Cupcake boxes', 'whatsapp': '',
        }

    def test_dashboard(self):
        self.assertEqual(self.client.get(reverse('launchpad:dashboard')).status_code, 200)

    def test_sample_prefill(self):
        response = self.client.get(reverse('launchpad:create') + '?sample=bakery')
        self.assertContains(response, 'Sweet Crumbs Bakery')

    def test_demo_creation(self):
        response = self.client.post(reverse('launchpad:create'), {**self.details, 'mode': 'demo'})
        self.assertEqual(response.status_code, 302)
        campaign = Campaign.objects.get()
        self.assertEqual(len(campaign.campaign['seven_day_plan']), 7)
        self.assertFalse(campaign.published)

    def test_preview_and_inquiry(self):
        kit, steps = demo_campaign(self.details)
        item = Campaign.objects.create(**self.details, mode='demo', campaign=kit, agent_steps=steps)
        self.assertContains(self.client.get(reverse('launchpad:preview', args=[item.slug])), 'Sweet Crumbs Bakery')
        response = self.client.post(reverse('launchpad:inquiry', args=[item.slug]), {
            'customer_name': 'Demo Student', 'email': 'student@example.com',
            'message': 'I would like to ask about an order.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Inquiry.objects.count(), 1)

    def test_publish_requires_confirmation(self):
        kit, steps = demo_campaign(self.details)
        item = Campaign.objects.create(**self.details, mode='demo', campaign=kit, agent_steps=steps)
        url = reverse('launchpad:publish', args=[item.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url, {})
        item.refresh_from_db()
        self.assertFalse(item.published)
        self.client.post(url, {'confirmed': 'yes'})
        item.refresh_from_db()
        self.assertTrue(item.published)
