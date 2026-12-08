"""Explainable rule-based readiness scoring; NOT an admission probability."""
from decimal import Decimal
from datetime import date
from .models import ScholarshipEligibilityRule

WEIGHTS={'cgpa':30,'ielts':15,'work_years':15,'publications':10,'age':10,'nationality':20}

def assess(scholarship,data):
    rule=getattr(scholarship,'rule',None)
    if rule is None:
        return {'score':None,'coverage':0,'items':[],'improvements':['No detailed eligibility rules have been reviewed for this scholarship. Read the official criteria.'],'official':False}
    checks=[('cgpa','CGPA',rule.min_cgpa,'minimum'),('ielts','IELTS',rule.min_ielts,'minimum'),('work_years','Work experience',rule.min_work_years,'minimum'),('publications','Research publications',rule.min_publications,'minimum'),('age','Age',rule.max_age,'maximum')]
    items=[];total=0;met=0;checked=0;improvements=[]
    for key,label,threshold,kind in checks:
        if threshold is None:continue
        weight=WEIGHTS[key];total+=weight
        raw=data.get(key)
        if raw is None or raw=='':
            items.append({'requirement':label,'status':'unknown','explanation':f'Add {label.lower()} to check this condition.'});continue
        value=Decimal(str(raw))
        if key=='cgpa':
            scale=Decimal(str(data.get('cgpa_scale') or 4))
            value=value*4/scale
        passes=value>=Decimal(str(threshold)) if kind=='minimum' else value<=Decimal(str(threshold))
        checked+=weight
        if passes:met+=weight
        needed='at least' if kind=='minimum' else 'at most'
        items.append({'requirement':label,'status':'met' if passes else 'gap','explanation':f'{label} requires {needed} {threshold}' + (' on a 4.0 scale' if key=='cgpa' else '')})
        if not passes:
            improvements.append(f"Improve {label.lower()} toward {threshold}" if kind=='minimum' else f'Check the age requirement of {threshold}')
    countries=list(rule.eligible_nationalities.values_list('pk',flat=True))
    if countries:
        total+=WEIGHTS['nationality']
        country=data.get('nationality')
        if not country:items.append({'requirement':'Nationality','status':'unknown','explanation':'Select a nationality to check the country restriction.'})
        else:
            checked+=WEIGHTS['nationality'];passes=int(country.pk if hasattr(country,'pk') else country) in countries
            if passes:met+=WEIGHTS['nationality']
            items.append({'requirement':'Nationality','status':'met' if passes else 'gap','explanation':'Eligible nationalities listed for this opportunity.' if passes else 'Your nationality is not on the currently listed eligible-country list.'})
            if not passes:improvements.append('Explore another scholarship that accepts your nationality.')
    score=round(100*met/total) if total else None
    coverage=round(100*checked/total) if total else 0
    if not items:improvements=['Specific eligibility thresholds have not been entered. Review the scholarship official page.']
    return {'score':score,'coverage':coverage,'items':items,'improvements':improvements,'official':rule.is_officially_verified}
