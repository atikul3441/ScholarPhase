"""Curated educational starter catalogue; NOT an exhaustive live feed.

Provider programme existence should be re-checked with the official source before publication.
Only a handful of dates below are marked confirmed (checked Nov 17, 2026).
Do not interpret missing dates as open calls. Illustrative threshold rules aren't official.
"""
from datetime import date
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from core.models import (Country,ScholarshipProvider,Scholarship,ScholarshipEligibilityRule,
 ScholarshipSubject,ScholarshipDocument,ScholarshipDeadline)

# COUNTRY | FLAG | PROGRAM | PROVIDER | TYPE | DEGREE | FUNDING | OFFICIAL LANDING PAGE
PROGRAMS='''
England|🇬🇧|Clarendon Scholarships|University of Oxford|university|Master|Fully funded|https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon
England|🇬🇧|Weidenfeld-Hoffmann Scholarships|University of Oxford|university|Master|Fully funded|https://www.whtrust.org/
England|🇬🇧|Oxford Pershing Square Graduate Scholarship|University of Oxford|university|Master|Fully funded|https://www.sbs.ox.ac.uk/oxford-experience/scholarships-and-funding/pershing-square-foundation-scholarships
England|🇬🇧|Gates Cambridge Scholarship|University of Cambridge|university|Master|Fully funded|https://www.gatescambridge.org/apply/
England|🇬🇧|Cambridge Trust Scholarships|University of Cambridge|university|Master|Partial|https://www.cambridgetrust.org/scholarships/
England|🇬🇧|Chevening Scholarships|UK Foreign Commonwealth and Development Office|government|Master|Fully funded|https://www.chevening.org/scholarships/
England|🇬🇧|GREAT Scholarships|British Council|organization|Master|Partial|https://study-uk.britishcouncil.org/scholarships-funding/great-scholarships
Scotland|🇬🇧|University of Glasgow International Leadership Scholarship|University of Glasgow|university|Master|Partial|https://www.gla.ac.uk/scholarships/
Scotland|🇬🇧|Edinburgh Global Online Learning Masters Scholarships|University of Edinburgh|university|Master|Tuition|https://www.ed.ac.uk/student-funding/postgraduate/e-learning/online-masters
Wales|🇬🇧|Cardiff University Vice-Chancellor International Scholarship|Cardiff University|university|Master|Partial|https://www.cardiff.ac.uk/study/international/funding-and-fees/international-scholarships
Wales|🇬🇧|Swansea University International Excellence Scholarship|Swansea University|university|Master|Partial|https://www.swansea.ac.uk/international-students/fees-and-funding/scholarships/
Northern Ireland|🇬🇧|Queen's University Belfast International Office Scholarship|Queen's University Belfast|university|Bachelor|Partial|https://www.qub.ac.uk/Study/InternationalStudents/InternationalScholarships/
Ireland|🇮🇪|Government of Ireland International Education Scholarship|Higher Education Authority Ireland|government|Master|Partial|https://hea.ie/policy/internationalisation/goi-ies/
Ireland|🇮🇪|Trinity Global Excellence Scholarship|Trinity College Dublin|university|Master|Partial|https://www.tcd.ie/study/international/scholarships/
Ireland|🇮🇪|UCD Global Excellence Scholarships|University College Dublin|university|Master|Partial|https://www.ucd.ie/global/scholarships/
Germany|🇩🇪|DAAD Study Scholarships|DAAD|organization|Master|Stipend|https://www.daad.de/en/studying-in-germany/scholarships/daad-scholarships/
Germany|🇩🇪|DAAD Development-Related Postgraduate Courses (EPOS)|DAAD|organization|Master|Stipend|https://www.daad.de/en/studying-in-germany/scholarships/daad-scholarships/
Germany|🇩🇪|Heinrich Böll Foundation Scholarships|Heinrich Böll Foundation|foundation|Master|Stipend|https://www.boell.de/en/scholarships
Germany|🇩🇪|Konrad-Adenauer-Stiftung Scholarships|Konrad Adenauer Foundation|foundation|Master|Stipend|https://www.kas.de/en/web/begabtenfoerderung-und-kultur/home
France|🇫🇷|France Excellence Eiffel Scholarship 2027|Campus France|government|Master|Stipend|https://www.campusfrance.org/en/france-excellence-eiffel-scholarship-program
Switzerland|🇨🇭|ETH Zurich Excellence Scholarship and Opportunity Programme|ETH Zurich|university|Master|Fully funded|https://ethz.ch/students/en/studies/financial/scholarships/excellencescholarship.html
Switzerland|🇨🇭|EPFL Excellence Fellowships|EPFL|university|Master|Partial|https://www.epfl.ch/education/master/fees-financial-support/scholarships/
Switzerland|🇨🇭|Swiss Government Excellence Scholarships|Swiss Confederation|government|Research|Stipend|https://www.sbfi.admin.ch/en/swiss-government-excellence-scholarships
Netherlands|🇳🇱|NL Scholarship|Nuffic Study in NL|government|Bachelor|Partial|https://www.studyinnl.org/finances/nl-scholarship
Netherlands|🇳🇱|Maastricht University NL High Potential Scholarship|Maastricht University|university|Master|Fully funded|https://www.maastrichtuniversity.nl/support/your-studies-begin/coming-maastricht-university-abroad/scholarships
Sweden|🇸🇪|Swedish Institute Scholarships for Global Professionals|Swedish Institute|government|Master|Fully funded|https://si.se/en/apply/scholarships/
Sweden|🇸🇪|Lund University Global Scholarship|Lund University|university|Master|Tuition|https://www.lunduniversity.lu.se/admissions/bachelors-and-masters-studies/scholarships-and-awards
Sweden|🇸🇪|Uppsala University Global Scholarship|Uppsala University|university|Master|Tuition|https://www.uu.se/en/study/scholarships
Denmark|🇩🇰|Danish Government Scholarships at University of Southern Denmark|University of Southern Denmark|university|Master|Partial|https://www.sdu.dk/en/uddannelse/fees_and_funding/scholarships
Finland|🇫🇮|Aalto University Excellence Scholarship|Aalto University|university|Master|Tuition|https://www.aalto.fi/en/study-at-aalto/scholarships-and-tuition-fees
Finland|🇫🇮|University of Helsinki International Master's Scholarships|University of Helsinki|university|Master|Tuition|https://www.helsinki.fi/en/admissions-and-education/tuition-fees-and-scholarships
Hungary|🇭🇺|Stipendium Hungaricum|Tempus Public Foundation|government|Bachelor|Fully funded|https://stipendiumhungaricum.hu/apply/
Hungary|🇭🇺|University of Debrecen Stipendium Hungaricum Routes|University of Debrecen|university|Master|Fully funded|https://edu.unideb.hu/p/stipendium-hungaricum-scholarship
Italy|🇮🇹|Italian Government MAECI Grants|Ministry of Foreign Affairs Italy|government|Master|Stipend|https://studyinitaly.esteri.it/
Italy|🇮🇹|International Talents at University of Bologna|University of Bologna|university|Master|Partial|https://www.unibo.it/en/study/study-grants-and-subsidies
Spain|🇪🇸|Fundación Carolina Scholarships|Fundación Carolina|foundation|Master|Partial|https://www.fundacioncarolina.es/en/
Belgium|🇧🇪|VLIR-UOS ICP Connect Scholarships|VLIR-UOS|organization|Master|Fully funded|https://www.vliruos.be/en/scholarships
Belgium|🇧🇪|Science@Leuven Scholarships|KU Leuven|university|Master|Partial|https://www.kuleuven.be/english/admissions/scholarships
Poland|🇵🇱|Poland My First Choice NAWA Programme|Polish National Agency for Academic Exchange|government|Master|Stipend|https://nawa.gov.pl/en/students/foreign-students
Türkiye|🇹🇷|Türkiye Scholarships|Türkiye Scholarships Office|government|Bachelor|Fully funded|https://turkiyeburslari.gov.tr/scholarshipsprograms
Türkiye|🇹🇷|Koç University Graduate Scholarships|Koç University|university|PhD|Fully funded|https://graduate.ku.edu.tr/
Japan|🇯🇵|Japanese Government MEXT Scholarship|Japan Ministry of Education MEXT|government|Master|Fully funded|https://www.studyinjapan.go.jp/en/planning/scholarships/mext-scholarships/
Japan|🇯🇵|JASSO Honors Scholarship for Privately Financed International Students|Japan Student Services Organization|government|Bachelor|Stipend|https://www.jasso.go.jp/en/ryugaku/scholarship_j/index.html
Japan|🇯🇵|University of Tokyo International Scholarships Information|University of Tokyo|university|Research|Partial|https://www.u-tokyo.ac.jp/en/prospective-students/scholarships.html
South Korea|🇰🇷|Global Korea Scholarship (GKS)|National Institute for International Education|government|Bachelor|Fully funded|https://www.studyinkorea.go.kr/en/plan/scholarship.do
South Korea|🇰🇷|KAIST International Student Scholarship|KAIST|university|Master|Fully funded|https://admission.kaist.ac.kr/intl-graduate/
South Korea|🇰🇷|Seoul National University Graduate Scholarships|Seoul National University|university|Master|Partial|https://en.snu.ac.kr/admission/graduate/scholarships
China|🇨🇳|Chinese Government Scholarship|China Scholarship Council|government|Master|Fully funded|https://www.campuschina.org/
China|🇨🇳|Schwarzman Scholars|Tsinghua University|university|Master|Fully funded|https://www.schwarzmanscholars.org/admissions/
China|🇨🇳|Yenching Academy Scholarship|Peking University|university|Master|Fully funded|https://yenchingacademy.pku.edu.cn/
Singapore|🇸🇬|Singapore International Graduate Award (SINGA)|A STAR Singapore|government|PhD|Fully funded|https://www.a-star.edu.sg/Scholarships/for-graduate-studies/singapore-international-graduate-award-singa
Singapore|🇸🇬|NUS Research Scholarship|National University of Singapore|university|PhD|Fully funded|https://nusgs.nus.edu.sg/scholarships/
Singapore|🇸🇬|Nanyang Scholarship|Nanyang Technological University|university|Bachelor|Fully funded|https://www.ntu.edu.sg/admissions/undergraduate/scholarships
Malaysia|🇲🇾|Malaysia International Scholarship|Ministry of Higher Education Malaysia|government|Master|Fully funded|https://biasiswa.mohe.gov.my/INTER/
Malaysia|🇲🇾|Malaysian Technical Cooperation Programme Scholarship|Ministry of Foreign Affairs Malaysia|government|Master|Fully funded|https://mtcp.kln.gov.my/
Indonesia|🇮🇩|Kemitraan Negara Berkembang (KNB) Scholarship|Ministry of Education Indonesia|government|Master|Fully funded|https://knb.kemdikbud.go.id/
Indonesia|🇮🇩|Darmasiswa Indonesian Scholarship|Darmasiswa RI|government|Any|Stipend|https://darmasiswa.kemdikbud.go.id/
Thailand|🇹🇭|Asian Institute of Technology Scholarships|Asian Institute of Technology|university|Master|Partial|https://ait.ac.th/financial/scholarships/
Australia|🇦🇺|Australia Awards Scholarships|Australian Department of Foreign Affairs and Trade|government|Master|Fully funded|https://www.dfat.gov.au/people-to-people/australia-awards/australia-awards-scholarships
Australia|🇦🇺|University of Melbourne Graduate Research Scholarships|University of Melbourne|university|PhD|Fully funded|https://scholarships.unimelb.edu.au/awards/graduate-research-scholarships
Australia|🇦🇺|University of Melbourne International Graduate Scholarship|University of Melbourne|university|Master|Partial|https://scholarships.unimelb.edu.au/awards/melbourne-international-graduate-scholarship
Australia|🇦🇺|Australian National University Chancellor's International Scholarship|Australian National University|university|Bachelor|Tuition|https://www.anu.edu.au/study/scholarships
New Zealand|🇳🇿|Manaaki New Zealand Scholarships|New Zealand Ministry of Foreign Affairs and Trade|government|Master|Fully funded|https://www.nzscholarships.govt.nz/
New Zealand|🇳🇿|University of Auckland International Student Excellence Scholarship|University of Auckland|university|Master|Partial|https://www.auckland.ac.nz/en/study/international-students/scholarships-loans-and-funding.html
New Zealand|🇳🇿|Wellington International Excellence Scholarships|Victoria University of Wellington|university|Bachelor|Partial|https://www.wgtn.ac.nz/scholarships
United States|🇺🇸|Fulbright Foreign Student Program|Fulbright Program|government|Master|Fully funded|https://foreign.fulbrightonline.org/
United States|🇺🇸|Knight-Hennessy Scholars|Stanford University|university|Master|Fully funded|https://knight-hennessy.stanford.edu/admission
United States|🇺🇸|Stanford Graduate Fellowships|Stanford University|university|PhD|Stipend|https://vpge.stanford.edu/fellowships-funding
Canada|🇨🇦|Lester B Pearson International Scholarship|University of Toronto|university|Bachelor|Fully funded|https://future.utoronto.ca/pearson/about/
Canada|🇨🇦|University of Toronto Scholars Program|University of Toronto|university|Bachelor|Partial|https://future.utoronto.ca/finances/awards/
Canada|🇨🇦|UBC International Scholars Program|University of British Columbia|university|Bachelor|Partial|https://you.ubc.ca/financial-planning/scholarships-awards-international-students/
Canada|🇨🇦|McCall MacBain Scholarships|McGill University|university|Master|Fully funded|https://mccallmacbainscholars.org/
Mexico|🇲🇽|AMEXCID Mexican Government Excellence Scholarships|Mexican Agency for International Development Cooperation|government|Master|Stipend|https://www.gob.mx/amexcid
South Africa|🇿🇦|Mandela Rhodes Scholarship|Mandela Rhodes Foundation|foundation|Master|Fully funded|https://www.mandelarhodes.org/scholarship/
South Africa|🇿🇦|Mastercard Foundation Scholars Program at UCT|University of Cape Town|university|Master|Fully funded|https://www.uct.ac.za/
Egypt|🇪🇬|AUC International Graduate Fellowships|American University in Cairo|university|Master|Stipend|https://www.aucegypt.edu/admissions/fellowships
United Arab Emirates|🇦🇪|MBZUAI Graduate Scholarships|Mohamed bin Zayed University of Artificial Intelligence|university|Master|Fully funded|https://mbzuai.ac.ae/study/admission-process/
United Arab Emirates|🇦🇪|Khalifa University Graduate Scholarships|Khalifa University|university|PhD|Fully funded|https://www.ku.ac.ae/scholarships
Saudi Arabia|🇸🇦|KAUST Fellowship|King Abdullah University of Science and Technology|university|PhD|Fully funded|https://admissions.kaust.edu.sa/
Qatar|🇶🇦|Qatar University International Students Scholarship|Qatar University|university|Bachelor|Partial|https://www.qu.edu.qa/students/admission/scholarships
Europe (multi-country)|🇪🇺|Erasmus Mundus Joint Masters Scholarships|European Commission Erasmus+|government|Master|Fully funded|https://erasmus-plus.ec.europa.eu/opportunities/individuals/students/erasmus-mundus-joint-masters
'''

# Confirmed specific dates from official pages, checked 2026-11-17.
DATES={
 'Chevening Scholarships':{'opening':'2026-08-04','closing':'2026-10-06','source':'https://www.chevening.org/scholarships/application-timeline/','note':'2027–28 scholarship application window; already closed as of 17 Nov 2026'},
 'ETH Zurich Excellence Scholarship and Opportunity Programme':{'opening':'2026-11-01','closing':'2026-11-30','source':'https://ethz.ch/students/en/studies/financial/scholarships/excellencescholarship.html','note':'2027 master intake'},
 'France Excellence Eiffel Scholarship 2027':{'closing':'2027-01-08','source':'https://www.campusfrance.org/en/actu/call-for-france-excellence-eiffel-applications-2027','note':'Institutional submission deadline; students must meet earlier university deadlines'},
}
FEATURED={'Clarendon Scholarships','Gates Cambridge Scholarship','ETH Zurich Excellence Scholarship and Opportunity Programme','France Excellence Eiffel Scholarship 2027','Global Korea Scholarship (GKS)','University of Melbourne Graduate Research Scholarships','Knight-Hennessy Scholars','Erasmus Mundus Joint Masters Scholarships'}
SAMPLE_RULES={'Clarendon Scholarships':{'min_cgpa':'3.60','min_ielts':'7.0'},'ETH Zurich Excellence Scholarship and Opportunity Programme':{'min_cgpa':'3.50','min_ielts':'6.5'},'University of Melbourne Graduate Research Scholarships':{'min_cgpa':'3.30','min_ielts':'6.5','min_publications':1},'Gates Cambridge Scholarship':{'min_cgpa':'3.50','min_ielts':'7.0'},'Global Korea Scholarship (GKS)':{'min_cgpa':'3.20'},'Knight-Hennessy Scholars':{'min_cgpa':'3.40','min_work_years':'1'},'Erasmus Mundus Joint Masters Scholarships':{'min_cgpa':'3.20','min_ielts':'6.5'},'Chevening Scholarships':{'min_work_years':'2'},'France Excellence Eiffel Scholarship 2027':{'min_cgpa':'3.40'},'NUS Research Scholarship':{'min_cgpa':'3.30','min_publications':1}}
DOCS=['Academic transcripts','Passport or identity document','Statement of purpose','Recommendation letters','Curriculum vitae (CV)']

def seed():
    count=0
    for row in PROGRAMS.strip().splitlines():
        country_name,flag,title,provider_name,provider_type,level,funding,url=row.split('|')
        country,_=Country.objects.get_or_create(name=country_name,defaults={'slug':slugify(country_name),'flag':flag})
        provider,_=ScholarshipProvider.objects.get_or_create(name=provider_name,country=country,defaults={'provider_type':provider_type,'website':url})
        if provider.provider_type!=provider_type:provider.provider_type=provider_type;provider.save(update_fields=['provider_type'])
        obj,created=Scholarship.objects.update_or_create(slug=slugify(title),defaults={
            'title':title,'country':country,'provider':provider,'level':level,'funding':funding,
            'official_url':url,'summary':f'Explore the {title} programme and review its published eligibility, application route, funding and next confirmed round on the official provider website.',
            'description':f'{title} is listed as a scholarship or student funding programme connected with {provider_name}. The programme may have degree-specific, nationality-specific or intake-specific eligibility conditions. Visit the official page for current details before preparing your application.',
            'tips':'A practical planning recommendation: start researching 6–12 months before your intended intake, arrange transcripts and references 3–6 months before the deadline, and confirm the exact application route with the provider. This advice is general and not an official programme calendar.',
            'featured':title in FEATURED,'is_published':True,
            'review_note':'Seeded for academic demonstration; programme and next intake must be revalidated by an admin.'})
        count+=int(created)
        if title in DATES:
            cfg=DATES[title]
            for typ in ('opening','closing'):
                if typ in cfg:
                    ScholarshipDeadline.objects.update_or_create(scholarship=obj,deadline_type=typ,date=date.fromisoformat(cfg[typ]),defaults={'is_confirmed':True,'source_url':cfg['source'],'label':cfg['note']})
        rule_data=SAMPLE_RULES.get(title)
        if rule_data:
            ScholarshipEligibilityRule.objects.update_or_create(scholarship=obj,defaults={**rule_data,'notes':'Academic demonstration: These numerical example thresholds are NOT certified official criteria. The official programme may use different scoring, academic scales, experience definitions and other requirements.','is_officially_verified':False})
        else:
            ScholarshipEligibilityRule.objects.get_or_create(scholarship=obj,defaults={'notes':'Requirements vary by the current official call. No numerical minimum has been verified for this entry.','is_officially_verified':False})
        for name in DOCS:
            ScholarshipDocument.objects.get_or_create(scholarship=obj,document_type=name,defaults={'required':False})
        ScholarshipSubject.objects.get_or_create(scholarship=obj,subject='Various fields (confirm official course list)')
    # An university may offer multiple scholarships; the reverse provider.scholarships
    # relation shows each of them automatically (Oxford, Melbourne, Cambridge, Toronto, etc.).
    return count,Scholarship.objects.count(),Country.objects.count()

class Command(BaseCommand):
    help='Load an illustrative country-organized worldwide scholarship starter catalogue; repeatable.'
    def handle(self,*args,**kwargs):
        created,total,countries=seed()
        self.stdout.write(self.style.SUCCESS(f'Created {created}; total {total} scholarship listings across {countries} destinations. Recheck official programme dates before publishing.'))
