from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.utils.text import slugify

DEGREES=[('Bachelor','Bachelor'),('Master','Master'),('PhD','PhD'),('Research','Research'),('Any','Any')]
FUNDING=[('Fully funded','Fully funded'),('Partial','Partial'),('Tuition','Tuition waiver'),('Stipend','Stipend')]
class User(AbstractUser):
    ROLE_CHOICES=[('student','Student'),('admin','Admin')]
    email=models.EmailField(unique=True)
    role=models.CharField(max_length=12,choices=ROLE_CHOICES,default='student')
    account_status=models.CharField(max_length=20,default='active')
    class Meta: db_table='users'
    def is_platform_admin(self): return self.is_staff or self.is_superuser or self.role=='admin'

class Country(models.Model):
    name=models.CharField(max_length=90,unique=True)
    slug=models.SlugField(max_length=100,unique=True)
    flag=models.CharField(max_length=8,blank=True)
    region=models.CharField(max_length=60,blank=True)
    class Meta: db_table='countries';ordering=['name'];verbose_name_plural='Countries'
    def __str__(self):return self.name

class StudentProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile')
    full_name=models.CharField(max_length=140,blank=True)
    nationality=models.ForeignKey(Country,on_delete=models.SET_NULL,null=True,blank=True)
    date_of_birth=models.DateField(null=True,blank=True)
    cgpa=models.DecimalField(max_digits=4,decimal_places=2,null=True,blank=True)
    cgpa_scale=models.DecimalField(max_digits=4,decimal_places=2,default=4)
    degree=models.CharField(max_length=20,choices=DEGREES,default='Bachelor')
    field_of_study=models.CharField(max_length=120,blank=True)
    work_years=models.DecimalField(max_digits=4,decimal_places=1,default=0)
    publications=models.PositiveSmallIntegerField(default=0)
    publication_venues=models.TextField(blank=True,help_text="Optional journal/conference names, publication URLs or DOIs; not automatically ranked.")
    bio=models.TextField(blank=True)
    class Meta: db_table='student_profiles'
    def __str__(self):return str(self.user)

class EducationRecord(models.Model):
    profile=models.ForeignKey(StudentProfile,on_delete=models.CASCADE,related_name='education_records')
    qualification=models.CharField(max_length=90)
    institution=models.CharField(max_length=180)
    country=models.ForeignKey(Country,on_delete=models.SET_NULL,null=True,blank=True)
    result=models.CharField(max_length=40,blank=True)
    level=models.CharField(max_length=30,choices=DEGREES,default='Bachelor')
    year=models.PositiveSmallIntegerField(null=True,blank=True)
    class Meta: db_table='education_records'
    def __str__(self):return self.qualification

class LanguageQualification(models.Model):
    profile=models.ForeignKey(StudentProfile,on_delete=models.CASCADE,related_name='languages')
    test_name=models.CharField(max_length=25,choices=[('IELTS','IELTS'),('TOEFL','TOEFL'),('Duolingo','Duolingo'),('Other','Other')])
    score=models.DecimalField(max_digits=6,decimal_places=1)
    taken_on=models.DateField(null=True,blank=True)
    class Meta: db_table='language_qualifications'
    def __str__(self):return f'{self.test_name}: {self.score}'

class ScholarshipProvider(models.Model):
    name=models.CharField(max_length=220)
    country=models.ForeignKey(Country,on_delete=models.SET_NULL,null=True,blank=True)
    provider_type=models.CharField(max_length=30,choices=[('university','University'),('government','Government'),('organization','Organization'),('foundation','Foundation')],default='university')
    website=models.URLField(blank=True)
    class Meta: db_table='scholarship_providers';ordering=['name'];constraints=[models.UniqueConstraint(fields=['name','country'],name='unique_provider_per_country')]
    def __str__(self):return self.name

class Scholarship(models.Model):
    title=models.CharField(max_length=250)
    slug=models.SlugField(unique=True,max_length=265)
    country=models.ForeignKey(Country,on_delete=models.PROTECT,related_name='scholarships')
    provider=models.ForeignKey(ScholarshipProvider,on_delete=models.PROTECT,related_name='scholarships')
    participating_universities=models.ManyToManyField(ScholarshipProvider,related_name='participating_scholarships',blank=True)
    summary=models.TextField()
    description=models.TextField(blank=True)
    level=models.CharField(max_length=20,choices=DEGREES,default='Master')
    funding=models.CharField(max_length=20,choices=FUNDING,default='Fully funded')
    award=models.CharField(max_length=180,blank=True)
    official_url=models.URLField()
    application_url=models.URLField(blank=True)
    tips=models.TextField(blank=True)
    featured=models.BooleanField(default=False)
    is_published=models.BooleanField(default=True)
    review_note=models.CharField(max_length=240,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta: db_table='scholarships';ordering=['title']
    def __str__(self):return self.title
    @property
    def verification_status(self):
        record=self.verifications.order_by('-reviewed_at','-pk').first()
        return record.decision if record else 'pending'
    @property
    def latest_deadline(self):
        d=self.deadlines.filter(deadline_type='closing',is_confirmed=True).order_by('-date').first()
        return d.date if d else None
    @property
    def application_status(self):
        today=timezone.localdate()
        dates=self.deadlines.filter(is_confirmed=True)
        opens=dates.filter(deadline_type='opening').order_by('-date').first()
        close=dates.filter(deadline_type='closing').order_by('-date').first()
        if close and today>close.date:return 'Closed'
        if opens and today<opens.date:return 'Upcoming'
        if opens and close and opens.date<=today<=close.date:return 'Open'
        return 'Dates to verify'

class ScholarshipEligibilityRule(models.Model):
    scholarship=models.OneToOneField(Scholarship,on_delete=models.CASCADE,related_name='rule')
    min_cgpa=models.DecimalField(max_digits=4,decimal_places=2,null=True,blank=True)
    min_ielts=models.DecimalField(max_digits=3,decimal_places=1,null=True,blank=True)
    min_work_years=models.DecimalField(max_digits=4,decimal_places=1,null=True,blank=True)
    min_publications=models.PositiveSmallIntegerField(null=True,blank=True)
    max_age=models.PositiveSmallIntegerField(null=True,blank=True)
    eligible_nationalities=models.ManyToManyField(Country,blank=True,related_name='eligible_rules')
    notes=models.TextField(blank=True)
    is_officially_verified=models.BooleanField(default=False)
    class Meta: db_table='scholarship_eligibility_rules'
    def __str__(self):return self.scholarship.title

class ScholarshipSubject(models.Model):
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE,related_name='subjects')
    subject=models.CharField(max_length=130)
    class Meta:db_table='scholarship_subjects';constraints=[models.UniqueConstraint(fields=['scholarship','subject'],name='unique_scholarship_subject')]
    def __str__(self):return self.subject

class ScholarshipDocument(models.Model):
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE,related_name='documents')
    document_type=models.CharField(max_length=130)
    required=models.BooleanField(default=True)
    class Meta:db_table='scholarship_documents';constraints=[models.UniqueConstraint(fields=['scholarship','document_type'],name='unique_scholarship_document')]
    def __str__(self):return self.document_type

class EligibilityAssessment(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='assessments',null=True,blank=True)
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE,related_name='assessments')
    score=models.PositiveSmallIntegerField(default=0)
    coverage=models.PositiveSmallIntegerField(default=0)
    submitted_data=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:db_table='eligibility_assessments';ordering=['-created_at']

class EligibilityAssessmentItem(models.Model):
    assessment=models.ForeignKey(EligibilityAssessment,on_delete=models.CASCADE,related_name='items')
    requirement=models.CharField(max_length=140)
    status=models.CharField(max_length=10,choices=[('met','Met'),('gap','Gap'),('unknown','Unknown')])
    explanation=models.CharField(max_length=255)
    class Meta:db_table='eligibility_assessment_items'

class ScholarshipRecommendation(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='recommendations')
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE)
    score=models.PositiveSmallIntegerField(default=0)
    reason=models.CharField(max_length=255,blank=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:db_table='scholarship_recommendations';constraints=[models.UniqueConstraint(fields=['user','scholarship'],name='unique_user_recommendation')]

class SavedScholarship(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='saved_items')
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE)
    saved_at=models.DateTimeField(auto_now_add=True)
    class Meta: db_table='saved_scholarships';constraints=[models.UniqueConstraint(fields=['user','scholarship'],name='unique_user_saved_scholarship')]

class ScholarshipDeadline(models.Model):
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE,related_name='deadlines')
    deadline_type=models.CharField(max_length=15,choices=[('opening','Opening'),('closing','Closing'),('priority','Priority'),('interview','Interview')],default='closing')
    date=models.DateField()
    label=models.CharField(max_length=160,blank=True)
    is_confirmed=models.BooleanField(default=False)
    source_url=models.URLField(blank=True)
    class Meta:db_table='scholarship_deadlines';ordering=['date']

class NotificationPreference(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='notification_preference')
    deadline_reminders=models.BooleanField(default=True)
    days_before=models.PositiveSmallIntegerField(default=14)
    class Meta:db_table='notification_preferences'

class Notification(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='notifications')
    title=models.CharField(max_length=200)
    message=models.TextField(blank=True)
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE,null=True,blank=True)
    is_read=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:db_table='notifications';ordering=['-created_at']

class DocumentChecklist(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='checklists')
    document=models.ForeignKey(ScholarshipDocument,on_delete=models.CASCADE)
    is_complete=models.BooleanField(default=False)
    completed_at=models.DateTimeField(null=True,blank=True)
    class Meta:db_table='document_checklists';constraints=[models.UniqueConstraint(fields=['user','document'],name='unique_user_document')]

class ScholarshipVerification(models.Model):
    scholarship=models.ForeignKey(Scholarship,on_delete=models.CASCADE,related_name='verifications')
    reviewer=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True)
    decision=models.CharField(max_length=15,choices=[('verified','Verified'),('rejected','Rejected'),('pending','Pending')],default='pending')
    source_url=models.URLField(blank=True)
    note=models.TextField(blank=True)
    reviewed_at=models.DateTimeField(auto_now_add=True)
    class Meta:db_table='scholarship_verifications';ordering=['-reviewed_at']

class AdminAuditLog(models.Model):
    admin=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True)
    action=models.CharField(max_length=70)
    target=models.CharField(max_length=180)
    details=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:db_table='admin_audit_logs'

class AnalyticsEvent(models.Model):
    event_type=models.CharField(max_length=70)
    scholarship=models.ForeignKey(Scholarship,on_delete=models.SET_NULL,null=True,blank=True)
    date=models.DateField(default=timezone.localdate)
    # Never record IP, location, name or search query in this analytics table.
    class Meta: db_table='analytics_events'
