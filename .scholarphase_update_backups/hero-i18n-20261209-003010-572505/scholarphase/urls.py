from django.contrib import admin
from django.urls import path,include
from core import views
admin.site.site_header='ScholarPhase Administration'
admin.site.site_title='ScholarPhase Admin'
admin.site.index_title='Scholarship management'
urlpatterns=[path('django-admin/',admin.site.urls),path('',include('core.urls'))]
