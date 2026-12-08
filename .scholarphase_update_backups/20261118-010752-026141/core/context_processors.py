from .models import Country

def site_data(request):
    return {'nav_countries':Country.objects.order_by('name')[:12]}
