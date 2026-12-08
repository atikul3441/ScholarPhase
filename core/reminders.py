"""Create on-site reminders when a student logs in or opens their dashboard.

No external API, scheduled worker, or database migration is required.
"""
from datetime import timedelta

from django.utils import timezone

from .models import Notification, NotificationPreference, ScholarshipDeadline


def generate_deadline_reminders_for_user(user, *, today=None):
    """Create at most one reminder per scholarship/confirmed closing date.

    All confirmed closing dates from today through the student's selected
    reminder window are considered. Repeated login/dashboard visits don't
    create duplicate notifications. Returns the number newly created.
    """
    if not user.is_authenticated or user.is_platform_admin():
        return 0

    preference, _ = NotificationPreference.objects.get_or_create(user=user)
    if not preference.deadline_reminders:
        return 0

    today = today or timezone.localdate()
    window_end = today + timedelta(days=preference.days_before)
    deadlines = (
        ScholarshipDeadline.objects.filter(
            scholarship__is_published=True,
            scholarship__savedscholarship__user=user,
            is_confirmed=True,
            deadline_type="closing",
            date__gte=today,
            date__lte=window_end,
        )
        .select_related("scholarship")
        .distinct()
    )
    created_count = 0
    for deadline in deadlines:
        remaining = (deadline.date - today).days
        title = f"Deadline {deadline.date.isoformat()}: {deadline.scholarship.title}"[:200]
        days_text = "today" if remaining == 0 else (
            "tomorrow" if remaining == 1 else f"in {remaining} days"
        )
        _, created = Notification.objects.get_or_create(
            user=user,
            scholarship=deadline.scholarship,
            title=title,
            defaults={
                "message": (
                    f"The confirmed scholarship closing date is {deadline.date:%d %b %Y} "
                    f"({days_text}). Verify the programme on its official website before applying."
                ),
            },
        )
        created_count += int(created)
    return created_count
