from .models import Country, Notification


def site_data(request):
    unread_count = 0
    if request.user.is_authenticated and not request.user.is_platform_admin():
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    return {
        'nav_countries': Country.objects.order_by('name')[:12],
        'unread_notification_count': unread_count,
    }
