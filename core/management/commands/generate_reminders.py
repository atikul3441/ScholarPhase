from django.core.management.base import BaseCommand

from core.models import User
from core.reminders import generate_deadline_reminders_for_user


class Command(BaseCommand):
    help = 'Optional batch generation of on-site deadline reminders for all students.'

    def handle(self, *args, **kwargs):
        created = 0
        user_ids = (
            User.objects.filter(saved_items__isnull=False)
            .distinct()
            .values_list('pk', flat=True)
        )
        for user in User.objects.filter(pk__in=user_ids).iterator():
            created += generate_deadline_reminders_for_user(user)
        self.stdout.write(self.style.SUCCESS(f'Created {created} reminder(s).'))
