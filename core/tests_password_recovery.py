"""Focused tests for ScholarPhase password reset and password change.
Run: python manage.py test core.tests_password_recovery
"""
import re
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    PASSWORD_RESET_TIMEOUT=3600,
)
class PasswordRecoveryTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username='scholarphase_recovery_student',
            email='recovery-student@example.com',
            password='StudentOld#2026',
        )

    def test_reset_form_and_request(self):
        page = self.client.get(reverse('sp_password_reset'))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'Forgot your password?')
        response = self.client.post(reverse('sp_password_reset'), {
            'email': 'recovery-student@example.com',
        })
        self.assertRedirects(response, reverse('sp_password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Reset your ScholarPhase password', mail.outbox[0].subject)

    def test_unknown_email_looks_the_same_and_sends_nothing(self):
        response = self.client.post(reverse('sp_password_reset'), {
            'email': 'not-an-account@example.com',
        })
        self.assertRedirects(response, reverse('sp_password_reset_done'))
        self.assertEqual(len(mail.outbox), 0)

    def test_reset_link_changes_password_and_is_one_time(self):
        self.client.post(reverse('sp_password_reset'), {'email': 'recovery-student@example.com'})
        body = mail.outbox[0].body
        match = re.search(r'https?://[^\s]+/account/password-reset/confirm/[^\s]+', body)
        self.assertIsNotNone(match, body)
        url = urlsplit(match.group(0)).path
        response = self.client.get(url, follow=True)
        self.assertEqual(response.status_code, 200)
        final_url = response.request['PATH_INFO']
        self.assertIn('/set-password/', final_url)
        response = self.client.post(final_url, {
            'new_password1': 'NewStudentPassword#2026',
            'new_password2': 'NewStudentPassword#2026',
        })
        self.assertRedirects(response, reverse('sp_password_reset_complete'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStudentPassword#2026'))
        self.assertFalse(self.user.check_password('StudentOld#2026'))
        used_link = self.client.get(url, follow=True)
        self.assertContains(used_link, 'Link expired or already used')

    def test_password_change_requires_login(self):
        response = self.client.get(reverse('sp_password_change'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('next=', response.url)

    def test_logged_in_user_can_change_password(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('sp_password_change'), {
            'old_password': 'StudentOld#2026',
            'new_password1': 'ChangedScholar#2026',
            'new_password2': 'ChangedScholar#2026',
        })
        self.assertRedirects(response, reverse('sp_password_change_done'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('ChangedScholar#2026'))
