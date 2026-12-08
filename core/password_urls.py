"""ScholarPhase password recovery and account security routes (Django 5.2)."""
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

urlpatterns = [
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='core/password_recovery/reset_form.html',
            email_template_name='core/password_recovery/reset_email.txt',
            subject_template_name='core/password_recovery/reset_subject.txt',
            success_url=reverse_lazy('sp_password_reset_done'),
        ),
        name='sp_password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='core/password_recovery/reset_done.html',
        ),
        name='sp_password_reset_done',
    ),
    path(
        'password-reset/confirm/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='core/password_recovery/reset_confirm.html',
            success_url=reverse_lazy('sp_password_reset_complete'),
        ),
        name='sp_password_reset_confirm',
    ),
    path(
        'password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='core/password_recovery/reset_complete.html',
        ),
        name='sp_password_reset_complete',
    ),
    path(
        'password-change/',
        auth_views.PasswordChangeView.as_view(
            template_name='core/password_recovery/change_form.html',
            success_url=reverse_lazy('sp_password_change_done'),
        ),
        name='sp_password_change',
    ),
    path(
        'password-change/done/',
        auth_views.PasswordChangeDoneView.as_view(
            template_name='core/password_recovery/change_done.html',
        ),
        name='sp_password_change_done',
    ),
]
