from django.contrib import admin
from django.urls import path,include
from core import views
admin.site.site_header='ScholarPhase Administration'
admin.site.site_title='ScholarPhase Admin'
admin.site.index_title='Scholarship management'
from core.scholarphase_i18n import translate_view as scholarphase_translate_view

urlpatterns=[
    # ScholarPhase full-page translation endpoint
    path('sp-i18n/translate/', scholarphase_translate_view, name='sp_i18n_translate'),path('admin/',admin.site.urls),path('',include('core.urls'))]

# ScholarPhase password recovery routes v1
from django.urls import path as _sp_pwd_path, include as _sp_pwd_include
urlpatterns += [
    _sp_pwd_path('account/', _sp_pwd_include('core.password_urls')),
]
