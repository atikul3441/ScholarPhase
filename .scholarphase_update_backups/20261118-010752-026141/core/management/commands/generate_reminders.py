from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import SavedScholarship,ScholarshipDeadline,Notification,NotificationPreference

class Command(BaseCommand):
    help='Generate on-site deadline reminders (run daily via scheduler/cron in deployment).'
    def handle(self,*args,**kwargs):
        count=0;today=timezone.localdate()
        for saved in SavedScholarship.objects.select_related('user','scholarship'):
            pref,_=NotificationPreference.objects.get_or_create(user=saved.user)
            if not pref.deadline_reminders:continue
            for d in ScholarshipDeadline.objects.filter(scholarship=saved.scholarship,is_confirmed=True,deadline_type='closing',date=today+timedelta(days=pref.days_before)):
                title=f'Deadline in {pref.days_before} days: {saved.scholarship.title}'
                if not Notification.objects.filter(user=saved.user,title=title,scholarship=saved.scholarship).exists():
                    Notification.objects.create(user=saved.user,title=title,scholarship=saved.scholarship,message=f'Official confirmed closing date: {d.date}. Check the original scholarship page.')
                    count+=1
        self.stdout.write(self.style.SUCCESS(f'Created {count} reminder(s).'))
