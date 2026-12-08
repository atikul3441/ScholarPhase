from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User,StudentProfile,Country,DEGREES,EducationRecord,LanguageQualification

class StyledFormMixin:
    def style(self):
        for field in self.fields.values():
            field.widget.attrs.setdefault('class','form-control')

class SignUpForm(StyledFormMixin,UserCreationForm):
    email=forms.EmailField(required=True)
    class Meta:
        model=User
        fields=('username','email','first_name','last_name','password1','password2')
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.style()
    def save(self,commit=True):
        user=super().save(commit=False);user.role='student'
        if commit:user.save()
        return user

class ProfileForm(StyledFormMixin,forms.ModelForm):
    class Meta:
        model=StudentProfile
        fields=['full_name','nationality','date_of_birth','cgpa','cgpa_scale','degree','field_of_study','work_years','publications','publication_venues','bio']
        widgets={'date_of_birth':forms.DateInput(attrs={'type':'date'}),'bio':forms.Textarea(attrs={'rows':3}),'publication_venues':forms.Textarea(attrs={'rows':2,'placeholder':'Journal, conference, DOI or links (optional)'})}
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.style()

class EligibilityForm(StyledFormMixin,forms.Form):
    cgpa=forms.DecimalField(min_value=0,max_value=10,decimal_places=2,required=False,label='Your CGPA',widget=forms.NumberInput(attrs={'step':'0.01','placeholder':'e.g. 3.65'}))
    cgpa_scale=forms.ChoiceField(choices=[('4','Out of 4.00'),('5','Out of 5.00'),('10','Out of 10.00')],initial='4',label='CGPA scale')
    degree=forms.ChoiceField(choices=[('','Select current / highest degree')]+DEGREES,required=False,label='Highest completed degree')
    nationality=forms.ModelChoiceField(queryset=Country.objects.all(),required=False,label='Nationality')
    ielts=forms.DecimalField(min_value=0,max_value=9,decimal_places=1,required=False,label='IELTS overall',widget=forms.NumberInput(attrs={'step':'0.5','placeholder':'e.g. 7.0'}))
    work_years=forms.DecimalField(min_value=0,max_value=60,decimal_places=1,required=False,label='Work experience (years)',widget=forms.NumberInput(attrs={'step':'0.5','placeholder':'e.g. 2'}))
    publications=forms.IntegerField(min_value=0,max_value=999,required=False,label='Research publications')
    publication_venues=forms.CharField(max_length=600,required=False,label='Publication titles / venues / DOI (optional)',widget=forms.Textarea(attrs={'rows':2,'placeholder':'List relevant journals, conferences or publication links'}))
    age=forms.IntegerField(min_value=12,max_value=100,required=False,label='Age')
    field_of_study=forms.CharField(max_length=120,required=False,label='Field of study',widget=forms.TextInput(attrs={'placeholder':'e.g. Computer Science'}))
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.style()

class EducationForm(StyledFormMixin,forms.ModelForm):
    class Meta:
        model=EducationRecord
        fields=['qualification','institution','country','result','level','year']
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.style()

class LanguageForm(StyledFormMixin,forms.ModelForm):
    class Meta:
        model=LanguageQualification
        fields=['test_name','score','taken_on']
        widgets={'taken_on':forms.DateInput(attrs={'type':'date'})}
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.style()
