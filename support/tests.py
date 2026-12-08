from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .models import SupportTicket

VALID = {
    'name': 'Asha Rao',
    'email': 'asha@example.com',
    'category': 'playback',
    'subject': 'Audio stops on lock screen',
    'message': 'When I lock my phone the song stops after a few seconds.',
    'platform': 'android',
    'app_version': '1.0.0',
}


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    SUPPORT_INBOX_EMAIL='support@example.com',
    DEFAULT_FROM_EMAIL='support@example.com',
    SUPPORT_SEND_CONFIRMATION=True,
)
class SupportTicketTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_creates_ticket_and_sends_emails(self):
        res = self.client.post('/api/support/', VALID, format='json')
        self.assertEqual(res.status_code, 201, res.data)
        self.assertTrue(res.data['reference'].startswith('DM-'))
        self.assertTrue(res.data['email_sent'])
        ticket = SupportTicket.objects.get()
        self.assertTrue(ticket.email_sent)
        self.assertEqual(len(mail.outbox), 2)
        inbox_mail, confirmation = mail.outbox
        self.assertEqual(inbox_mail.to, ['support@example.com'])
        self.assertEqual(inbox_mail.reply_to, ['asha@example.com'])
        self.assertEqual(confirmation.to, ['asha@example.com'])

    def test_rejects_invalid_input(self):
        res = self.client.post('/api/support/', {**VALID, 'email': 'nope', 'message': 'short'}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('email', res.data)
        self.assertIn('message', res.data)
        self.assertEqual(SupportTicket.objects.count(), 0)

    def test_strips_header_injection_from_subject(self):
        res = self.client.post('/api/support/', {**VALID, 'subject': 'Hi\r\nBcc: evil@example.com'}, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertNotIn('\n', SupportTicket.objects.get().subject)
        self.assertNotIn('\n', mail.outbox[0].subject)

    def test_honeypot_drops_bots(self):
        res = self.client.post('/api/support/', {**VALID, 'website': 'http://spam'}, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(SupportTicket.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(SUPPORT_INBOX_EMAIL='')
    def test_saves_ticket_when_email_not_configured(self):
        res = self.client.post('/api/support/', VALID, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertFalse(res.data['email_sent'])
        self.assertEqual(SupportTicket.objects.count(), 1)

    def test_rate_limited(self):
        for _ in range(5):
            self.assertEqual(self.client.post('/api/support/', VALID, format='json').status_code, 201)
        self.assertEqual(self.client.post('/api/support/', VALID, format='json').status_code, 429)

    def test_get_not_allowed(self):
        self.assertEqual(self.client.get('/api/support/').status_code, 405)
