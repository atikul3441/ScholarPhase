from decimal import Decimal
from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import (User,Country,ScholarshipProvider,Scholarship,
 ScholarshipEligibilityRule,ScholarshipDeadline,EligibilityAssessment,SavedScholarship)
from .services import assess

class ScholarPhaseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.country=Country.objects.create(name='England',slug='england',flag='🏴')
        cls.provider=ScholarshipProvider.objects.create(name='Example University',country=cls.country)
        cls.scholarship=Scholarship.objects.create(title='Test Grant',slug='test-grant',country=cls.country,provider=cls.provider,summary='Testing',official_url='https://example.org/')
        ScholarshipEligibilityRule.objects.create(scholarship=cls.scholarship,min_cgpa=Decimal('3.50'),min_ielts=Decimal('7.0'),min_work_years=Decimal('2'),is_officially_verified=False)
        cls.student=User.objects.create_user(username='student',email='student@example.org',password='Testing-pass123!')
        cls.staff=User.objects.create_user(username='admin',email='admin@example.org',password='Testing-pass123!',is_staff=True)

    def test_home_and_country_accessible_to_guests(self):
        self.assertEqual(self.client.get(reverse('home')).status_code,200)
        self.assertEqual(self.client.get(reverse('country_detail',args=['england'])).status_code,200)

    def test_guest_eligibility_not_saved(self):
        response=self.client.post(reverse('eligibility',args=['test-grant']),data={'cgpa':'3.75','cgpa_scale':'4','ielts':'7.5','work_years':'2'})
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'Your readiness snapshot')
        self.assertEqual(EligibilityAssessment.objects.count(),0)

    def test_student_eligibility_is_saved(self):
        self.client.force_login(self.student)
        response=self.client.post(reverse('eligibility',args=['test-grant']),data={'cgpa':'3.75','cgpa_scale':'4','ielts':'7.5','work_years':'2'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(EligibilityAssessment.objects.filter(user=self.student).count(),1)

    def test_explicit_gap_and_unknown_scores(self):
        result=assess(self.scholarship,{'cgpa':Decimal('3.75'),'cgpa_scale':'4','ielts':None,'work_years':Decimal('0')})
        self.assertLess(result['score'],100)
        self.assertLess(result['coverage'],100)
        self.assertEqual([item['status'] for item in result['items']],['met','unknown','gap'])

    def test_status_requires_confirmed_opening_and_closing(self):
        self.assertEqual(self.scholarship.application_status,'Dates to verify')
        ScholarshipDeadline.objects.create(scholarship=self.scholarship,deadline_type='opening',date=timezone.localdate()-timedelta(days=2),is_confirmed=True)
        ScholarshipDeadline.objects.create(scholarship=self.scholarship,deadline_type='closing',date=timezone.localdate()+timedelta(days=2),is_confirmed=True)
        self.assertEqual(self.scholarship.application_status,'Open')

    def test_student_save(self):
        self.client.force_login(self.student)
        response=self.client.post(reverse('toggle_save',args=['test-grant']))
        self.assertEqual(response.status_code,302)
        self.assertTrue(SavedScholarship.objects.filter(user=self.student).exists())

    def test_staff_only_portal(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse('admin_portal')).status_code,302)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('admin_portal')).status_code,200)

    def test_student_cannot_claim_staff_role_on_signup(self):
        response=self.client.post(reverse('signup'),data={'username':'newperson','email':'newperson@example.org','password1':'VerySecure123!','password2':'VerySecure123!','role':'admin'})
        self.assertEqual(response.status_code,302)
        self.assertEqual(User.objects.get(username='newperson').role,'student')

class AutomaticReminderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.country = Country.objects.create(name='Canada', slug='canada')
        cls.provider = ScholarshipProvider.objects.create(name='Test Provider', country=cls.country)
        cls.scholarship = Scholarship.objects.create(
            title='Test Deadline Award', slug='test-deadline-award',
            country=cls.country, provider=cls.provider,
            summary='Testing reminders', official_url='https://example.org/award/',
        )
        cls.student = User.objects.create_user(
            username='reminderstudent', email='reminder@example.org', password='Testing-pass123!'
        )

    def make_deadline(self, days, *, confirmed=True):
        return ScholarshipDeadline.objects.create(
            scholarship=self.scholarship, deadline_type='closing',
            date=timezone.localdate() + timedelta(days=days), is_confirmed=confirmed,
        )

    def test_login_creates_one_reminder_without_duplicates(self):
        from .models import Notification
        SavedScholarship.objects.create(user=self.student, scholarship=self.scholarship)
        self.make_deadline(10)
        response = self.client.post(reverse('login'), {
            'username': 'reminderstudent', 'password': 'Testing-pass123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Notification.objects.filter(user=self.student).count(), 1)
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'unread deadline reminder')
        self.client.get(reverse('dashboard'))
        self.client.post(reverse('logout'))
        self.client.post(reverse('login'), {
            'username': 'reminderstudent', 'password': 'Testing-pass123!',
        })
        self.assertEqual(Notification.objects.filter(user=self.student).count(), 1)

    def test_ignores_unconfirmed_and_outside_reminder_window(self):
        from .models import Notification
        SavedScholarship.objects.create(user=self.student, scholarship=self.scholarship)
        self.make_deadline(2, confirmed=False)
        self.make_deadline(30)
        self.client.force_login(self.student)
        self.client.get(reverse('dashboard'))
        self.assertFalse(Notification.objects.filter(user=self.student).exists())
        self.make_deadline(7)
        self.client.get(reverse('dashboard'))
        self.assertEqual(Notification.objects.filter(user=self.student).count(), 1)

    def test_disabled_preferences_are_respected(self):
        from .models import Notification, NotificationPreference
        SavedScholarship.objects.create(user=self.student, scholarship=self.scholarship)
        self.make_deadline(3)
        NotificationPreference.objects.create(user=self.student, deadline_reminders=False)
        self.client.post(reverse('login'), {
            'username': 'reminderstudent', 'password': 'Testing-pass123!',
        })
        self.assertFalse(Notification.objects.filter(user=self.student).exists())

    def test_saving_a_scholarship_checks_the_deadline_immediately(self):
        from .models import Notification
        self.make_deadline(8)
        self.client.force_login(self.student)
        self.client.post(reverse('toggle_save', kwargs={'slug': self.scholarship.slug}))
        self.assertEqual(Notification.objects.filter(user=self.student).count(), 1)

    def test_expanding_preference_window_generates_reminder(self):
        from .models import Notification
        SavedScholarship.objects.create(user=self.student, scholarship=self.scholarship)
        self.make_deadline(20)
        self.client.force_login(self.student)
        self.client.get(reverse('notifications'))
        self.assertFalse(Notification.objects.filter(user=self.student).exists())
        self.client.post(reverse('notifications'), {'deadline_reminders': 'on', 'days_before': '30'})
        self.assertEqual(Notification.objects.filter(user=self.student).count(), 1)
        self.client.post(reverse('notifications'), {'action': 'read'})
        self.client.get(reverse('notifications'))
        self.assertEqual(Notification.objects.filter(user=self.student, is_read=False).count(), 0)
