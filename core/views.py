from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count,Q,OuterRef,Subquery
from django.http import Http404,HttpResponseForbidden
from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.utils import timezone
from .models import (Country,Scholarship,ScholarshipProvider,StudentProfile,EligibilityAssessment,EligibilityAssessmentItem,
 ScholarshipRecommendation,SavedScholarship,ScholarshipDeadline,ScholarshipDocument,DocumentChecklist,
 ScholarshipVerification,AdminAuditLog,AnalyticsEvent,Notification,NotificationPreference,LanguageQualification,EducationRecord)
from .forms import SignUpForm,ProfileForm,EligibilityForm,EducationForm,LanguageForm
from .services import assess
from .reminders import generate_deadline_reminders_for_user


class StudentLoginView(LoginView):
    """Check reminders immediately after a successful login."""
    template_name = "registration/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        generate_deadline_reminders_for_user(self.request.user)
        return response

def scholarship_queryset():
    return Scholarship.objects.filter(is_published=True).select_related('country','provider').prefetch_related('deadlines')

def home(request):
    featured=scholarship_queryset().filter(featured=True)[:6]
    if not featured:featured=scholarship_queryset()[:6]
    return render(request,'core/home.html',{'featured':featured,'country_spotlight':Country.objects.annotate(scholarship_count=Count('scholarships',filter=Q(scholarships__is_published=True))).filter(scholarship_count__gt=0).order_by('-scholarship_count','name')[:8],
        'total_scholarships':scholarship_queryset().count(),'total_countries':Country.objects.filter(scholarships__is_published=True).distinct().count(),'total_universities':ScholarshipProvider.objects.filter(provider_type='university',scholarships__isnull=False).distinct().count()})

def scholarship_list(request):
    qs=scholarship_queryset()
    q=request.GET.get('q','').strip()[:100];country=request.GET.get('country','');level=request.GET.get('level','');funding=request.GET.get('funding','');status=request.GET.get('status','');provider=request.GET.get('provider','')
    if q:qs=qs.filter(Q(title__icontains=q)|Q(summary__icontains=q)|Q(provider__name__icontains=q)|Q(country__name__icontains=q)|Q(subjects__subject__icontains=q)).distinct()
    if country:qs=qs.filter(country__slug=country)
    if level:qs=qs.filter(level=level)
    if funding:qs=qs.filter(funding=funding)
    if provider and provider.isdigit():qs=qs.filter(provider_id=int(provider))
    # Application status is evaluated from confirmed deadline records, never assumed.
    scholarships=list(qs.order_by('-featured','title'))
    if status:scholarships=[s for s in scholarships if s.application_status==status]
    return render(request,'core/list.html',{'scholarships':scholarships,'countries':Country.objects.all(),'providers':ScholarshipProvider.objects.order_by('name'),'filters':{'q':q,'country':country,'provider':provider,'level':level,'funding':funding,'status':status}})

def countries(request):
    qs=Country.objects.annotate(scholarship_count=Count('scholarships',filter=Q(scholarships__is_published=True))).order_by('name')
    return render(request,'core/countries.html',{'countries':qs})

def country_detail(request,slug):
    country=get_object_or_404(Country,slug=slug)
    scholarships=scholarship_queryset().filter(country=country).order_by('provider__name','title')
    providers=ScholarshipProvider.objects.filter(scholarships__in=scholarships,provider_type='university').annotate(count=Count('scholarships',filter=Q(scholarships__in=scholarships))).distinct().order_by('name')
    return render(request,'core/country.html',{'country':country,'scholarships':scholarships,'providers':providers})

def university_detail(request,pk):
    provider=get_object_or_404(ScholarshipProvider,pk=pk)
    scholarships=scholarship_queryset().filter(Q(provider=provider)|Q(participating_universities=provider)).distinct()
    return render(request,'core/university.html',{'provider':provider,'scholarships':scholarships})

def scholarship_detail(request,slug):
    scholarship=get_object_or_404(scholarship_queryset(),slug=slug)
    if not request.session.get(f'viewed_{scholarship.pk}'):
        AnalyticsEvent.objects.create(event_type='scholarship_detail_view',scholarship=scholarship)
        request.session[f'viewed_{scholarship.pk}']=True
    saved=False
    if request.user.is_authenticated:saved=SavedScholarship.objects.filter(user=request.user,scholarship=scholarship).exists()
    alternatives=scholarship_queryset().filter(country=scholarship.country).exclude(pk=scholarship.pk)[:3]
    return render(request,'core/detail.html',{'scholarship':scholarship,'saved':saved,'alternatives':alternatives})

def eligibility(request,slug):
    scholarship=get_object_or_404(scholarship_queryset(),slug=slug)
    initial={}
    if request.user.is_authenticated:
        profile=StudentProfile.objects.filter(user=request.user).first()
        if profile:
            initial={'cgpa':profile.cgpa,'cgpa_scale':str(int(profile.cgpa_scale)),'degree':profile.degree,'nationality':profile.nationality,'work_years':profile.work_years,'publications':profile.publications,'publication_venues':profile.publication_venues,'field_of_study':profile.field_of_study}
            lang=LanguageQualification.objects.filter(profile=profile,test_name='IELTS').order_by('-taken_on').first()
            if lang:initial['ielts']=lang.score
    form=EligibilityForm(request.POST or None,initial=initial)
    result=None;alternatives=[]
    if request.method=='POST' and form.is_valid():
        result=assess(scholarship,form.cleaned_data)
        if request.user.is_authenticated:
            safe_data={k:(v.pk if hasattr(v,'pk') else str(v) if v is not None else None) for k,v in form.cleaned_data.items()}
            assessment=EligibilityAssessment.objects.create(user=request.user,scholarship=scholarship,score=result['score'] or 0,coverage=result['coverage'],submitted_data=safe_data)
            EligibilityAssessmentItem.objects.bulk_create([EligibilityAssessmentItem(assessment=assessment,**item) for item in result['items']])
        alternatives=scholarship_queryset().filter(country=scholarship.country).exclude(pk=scholarship.pk)[:4]
    return render(request,'core/eligibility.html',{'scholarship':scholarship,'form':form,'result':result,'alternatives':alternatives})

def signup(request):
    if request.user.is_authenticated:return redirect('dashboard')
    form=SignUpForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        user=form.save();StudentProfile.objects.create(user=user,full_name=f'{user.first_name} {user.last_name}'.strip())
        NotificationPreference.objects.create(user=user)
        login(request,user);generate_deadline_reminders_for_user(user);messages.success(request,'Account created. Your ScholarPhase journey starts here!');return redirect('dashboard')
    return render(request,'registration/signup.html',{'form':form})

@login_required
def dashboard(request):
    if request.user.is_platform_admin():return redirect('admin_portal')
    generate_deadline_reminders_for_user(request.user)
    profile,created=StudentProfile.objects.get_or_create(user=request.user)
    saved_items=SavedScholarship.objects.filter(user=request.user).select_related('scholarship','scholarship__country')
    assessments=EligibilityAssessment.objects.filter(user=request.user).select_related('scholarship')[:5]
    upcoming_deadlines=ScholarshipDeadline.objects.filter(scholarship__savedscholarship__user=request.user,is_confirmed=True,deadline_type='closing',date__gte=timezone.localdate()).select_related('scholarship').order_by('date')[:5]
    return render(request,'core/dashboard.html',{'profile':profile,'saved_items':saved_items[:4],'assessments':assessments,'saved_count':saved_items.count(),'upcoming_deadlines':upcoming_deadlines,'notifications_count':Notification.objects.filter(user=request.user,is_read=False).count()})

@login_required
def profile(request):
    obj,_=StudentProfile.objects.get_or_create(user=request.user)
    form=ProfileForm(request.POST or None,instance=obj)
    if request.method=='POST' and form.is_valid():form.save();messages.success(request,'Profile updated.');return redirect('profile')
    return render(request,'core/profile.html',{'form':form,'profile':obj,'education_records':obj.education_records.all(),'language_records':obj.languages.all(),'education_form':EducationForm(),'language_form':LanguageForm()})

@login_required
def toggle_save(request,slug):
    if request.method!='POST':return HttpResponseForbidden('POST required')
    scholarship=get_object_or_404(scholarship_queryset(),slug=slug)
    saved,created=SavedScholarship.objects.get_or_create(user=request.user,scholarship=scholarship)
    if not created:saved.delete();messages.info(request,'Removed from your saved scholarships.')
    else:
        generate_deadline_reminders_for_user(request.user)
        messages.success(request,'Scholarship saved to your dashboard.')
    return redirect('scholarship_detail',slug=slug)

@login_required
def saved(request):
    items=SavedScholarship.objects.filter(user=request.user).select_related('scholarship','scholarship__country')
    return render(request,'core/saved.html',{'items':items})

def compare(request):
    selected=[]
    for raw in request.GET.getlist('ids')[:3]:
        if raw.isdigit():selected.append(int(raw))
    scholarships=list(scholarship_queryset().filter(pk__in=selected))
    options=scholarship_queryset().order_by('title')
    return render(request,'core/compare.html',{'scholarships':scholarships,'options':options,'selected':selected})

def upcoming(request):
    deadlines=ScholarshipDeadline.objects.filter(scholarship__is_published=True,is_confirmed=True,deadline_type='closing',date__gte=timezone.localdate()).select_related('scholarship','scholarship__country').order_by('date')[:80]
    return render(request,'core/upcoming.html',{'deadlines':deadlines})

def calendar(request):
    deadlines=ScholarshipDeadline.objects.filter(scholarship__is_published=True,is_confirmed=True,date__gte=timezone.localdate()).select_related('scholarship').order_by('date')[:120]
    return render(request,'core/calendar.html',{'deadlines':deadlines,'events':[{'title':d.scholarship.title+' — '+d.get_deadline_type_display(),'start':d.date.isoformat(),'url':reverse('scholarship_detail',args=[d.scholarship.slug])} for d in deadlines]})

@login_required
def documents(request):
    if request.method=='POST':
        doc=get_object_or_404(ScholarshipDocument,pk=request.POST.get('document_id'),scholarship__savedscholarship__user=request.user)
        entry,_=DocumentChecklist.objects.get_or_create(user=request.user,document=doc)
        entry.is_complete=not entry.is_complete;entry.completed_at=timezone.now() if entry.is_complete else None;entry.save()
        return redirect('documents')
    docs=ScholarshipDocument.objects.filter(scholarship__savedscholarship__user=request.user).select_related('scholarship').distinct()
    completed=set(DocumentChecklist.objects.filter(user=request.user,is_complete=True).values_list('document_id',flat=True))
    return render(request,'core/documents.html',{'documents':docs,'completed':completed})

@login_required
def notifications(request):
    if request.method=='POST':
        if request.POST.get('action')=='read':Notification.objects.filter(user=request.user).update(is_read=True)
        else:
            preference,_=NotificationPreference.objects.get_or_create(user=request.user)
            preference.deadline_reminders='deadline_reminders' in request.POST
            try:preference.days_before=min(90,max(1,int(request.POST.get('days_before',14))))
            except ValueError:preference.days_before=14
            preference.save()
            generate_deadline_reminders_for_user(request.user)
        return redirect('notifications')
    generate_deadline_reminders_for_user(request.user)
    preference,_=NotificationPreference.objects.get_or_create(user=request.user)
    return render(request,'core/notifications.html',{'items':Notification.objects.filter(user=request.user)[:60],'preference':preference})

@login_required
def recommendations(request):
    profile,_=StudentProfile.objects.get_or_create(user=request.user)
    data={'cgpa':profile.cgpa,'cgpa_scale':profile.cgpa_scale,'work_years':profile.work_years,'publications':profile.publications,'nationality':profile.nationality}
    results=[]
    for scholarship in scholarship_queryset()[:120]:
        result=assess(scholarship,data)
        if result['score'] is not None:
            # score is readiness against recorded rules, not a grant success prediction.
            results.append({'scholarship':scholarship,'score':result['score'],'coverage':result['coverage']})
            ScholarshipRecommendation.objects.update_or_create(user=request.user,scholarship=scholarship,defaults={'score':result['score'],'reason':'Profile-to-rule readiness estimate'})
    results.sort(key=lambda x:(x['score']*x['coverage'],x['coverage']),reverse=True)
    return render(request,'core/recommendations.html',{'results':results[:20],'profile':profile})

@user_passes_test(lambda u:u.is_authenticated and u.is_platform_admin(),login_url='login')
def admin_portal(request):
    latest=ScholarshipVerification.objects.filter(scholarship=OuterRef('pk')).order_by('-reviewed_at','-pk').values('decision')[:1]
    reviewed=Scholarship.objects.annotate(latest_decision=Subquery(latest))
    total=Scholarship.objects.count()
    pending=reviewed.exclude(latest_decision='verified').select_related('country')[:30]
    raw={d['date']:d['total'] for d in AnalyticsEvent.objects.filter(date__gte=timezone.localdate()-timedelta(days=6)).values('date').annotate(total=Count('pk'))}
    daily=[{'date':timezone.localdate()-timedelta(days=i),'count':raw.get(timezone.localdate()-timedelta(days=i),0)} for i in range(6,-1,-1)]
    high=max([d['count'] for d in daily]+[1])
    for d in daily:d['bar_pct']=round(100*d['count']/high)
    return render(request,'core/admin_portal.html',{'total':total,'pending':pending,'students':StudentProfile.objects.count(),'checks':EligibilityAssessment.objects.count(),'views':AnalyticsEvent.objects.count(),'verified':reviewed.filter(latest_decision='verified').count(),'daily_views':daily,'audit':AdminAuditLog.objects.select_related('admin').order_by('-created_at')[:10]})

@user_passes_test(lambda u:u.is_authenticated and u.is_platform_admin(),login_url='login')
def verify_scholarship(request,pk):
    if request.method!='POST':return HttpResponseForbidden('POST required')
    scholarship=get_object_or_404(Scholarship,pk=pk)
    source_url=request.POST.get('source_url','').strip()
    if not source_url.startswith('https://'):
        messages.error(request,'Add a working official HTTPS verification URL.');return redirect('admin_portal')
    decision=request.POST.get('decision')
    if decision not in ('verified','rejected'):return HttpResponseForbidden('Invalid decision')
    ScholarshipVerification.objects.create(scholarship=scholarship,reviewer=request.user,decision=decision,source_url=source_url,note=request.POST.get('note','')[:500])
    AdminAuditLog.objects.create(admin=request.user,action=f'scholarship_{decision}',target=scholarship.title,details={'source_url':source_url})
    messages.success(request,f'{scholarship.title} marked {decision}.');return redirect('admin_portal')

@login_required
def add_education(request):
    if request.method!='POST':return HttpResponseForbidden('POST required')
    profile,_=StudentProfile.objects.get_or_create(user=request.user)
    form=EducationForm(request.POST)
    if form.is_valid():
        record=form.save(commit=False);record.profile=profile;record.save();messages.success(request,'Education record saved.')
    else:messages.error(request,'Please check the education details and retry.')
    return redirect('profile')

@login_required
def delete_education(request,pk):
    if request.method!='POST':return HttpResponseForbidden('POST required')
    get_object_or_404(EducationRecord,pk=pk,profile__user=request.user).delete()
    messages.success(request,'Education record removed.');return redirect('profile')

@login_required
def add_language(request):
    if request.method!='POST':return HttpResponseForbidden('POST required')
    profile,_=StudentProfile.objects.get_or_create(user=request.user)
    form=LanguageForm(request.POST)
    if form.is_valid():
        record=form.save(commit=False);record.profile=profile;record.save();messages.success(request,'Language qualification saved.')
    else:messages.error(request,'Please check the test score and date.')
    return redirect('profile')

@login_required
def delete_language(request,pk):
    if request.method!='POST':return HttpResponseForbidden('POST required')
    get_object_or_404(LanguageQualification,pk=pk,profile__user=request.user).delete()
    messages.success(request,'Language qualification removed.');return redirect('profile')
