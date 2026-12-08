from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *
admin.site.register(User,UserAdmin)
@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display=['title','country','provider','level','funding','is_published','updated_at']
    list_filter=['country','level','funding','is_published']
    search_fields=['title','provider__name','country__name']
    prepopulated_fields={'slug':('title',)}
    filter_horizontal=['participating_universities']
    list_editable=['is_published']
class DeadlineInline(admin.TabularInline):
    model=ScholarshipDeadline;extra=0
# Register all reference & operational tables so admins can update data without code changes.
for model in [Country,StudentProfile,EducationRecord,LanguageQualification,ScholarshipProvider,ScholarshipEligibilityRule,ScholarshipSubject,ScholarshipDocument,EligibilityAssessment,EligibilityAssessmentItem,ScholarshipRecommendation,SavedScholarship,ScholarshipDeadline,NotificationPreference,Notification,DocumentChecklist,ScholarshipVerification,AdminAuditLog,AnalyticsEvent]:
    admin.site.register(model)
