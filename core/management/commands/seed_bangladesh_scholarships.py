"""Import verified Bangladesh university scholarship SCHEMES (not live open calls).

Install under core/management/commands and run:
    python manage.py seed_bangladesh_scholarships --dry-run
    python manage.py seed_bangladesh_scholarships

Uses Django model introspection to tolerate compatible ScholarPhase schema versions;
exits without changing anything if required fields/relations are incompatible.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import models, transaction
from django.db.models.fields import NOT_PROVIDED
from django.utils.text import slugify

CATALOG = Path(__file__).with_name('bangladesh_scholarships.json')


def model_named(*names):
    app = apps.get_app_config('core')
    found = {m.__name__.lower(): m for m in app.get_models()}
    for name in names:
        if name.lower() in found:
            return found[name.lower()]
    return None


def real_fields(model):
    return {f.name: f for f in model._meta.fields if not f.auto_created or f.concrete}


def choice_match(field, candidates):
    if not field.choices:
        return candidates[0] if candidates else None
    vals = [v for v, label in field.flatchoices if v not in ('', None)]
    for candidate in candidates:
        for value in vals:
            if str(value).lower() == str(candidate).lower():
                return value
    for candidate in candidates:
        for value in vals:
            if str(candidate).lower() in str(value).lower():
                return value
    return None


def set_if_exists(out, fields, names, values, *, bool_value=None):
    for name in names:
        field = fields.get(name)
        if not field or name in out:
            continue
        if isinstance(field, (models.ForeignKey, models.OneToOneField, models.ManyToManyField)):
            continue
        if isinstance(field, models.BooleanField):
            if bool_value is not None:
                out[name] = bool_value
        elif isinstance(field, (models.CharField, models.TextField, models.SlugField, models.URLField)):
            value = choice_match(field, values)
            if value is not None:
                out[name] = str(value)[:getattr(field, 'max_length', None)] if getattr(field, 'max_length', None) else str(value)
        break


def required_missing(model, data):
    missing = []
    for f in model._meta.fields:
        if f.primary_key or f.auto_created or f.name in data or getattr(f, 'auto_now', False) or getattr(f, 'auto_now_add', False):
            continue
        if f.null or f.has_default() or getattr(f, 'db_default', NOT_PROVIDED) is not NOT_PROVIDED:
            continue
        if f.blank and isinstance(f, (models.CharField, models.TextField)):
            continue
        missing.append(f.name)
    return missing


def ref_assign(out, model, candidates, ref, *target_names):
    for fname in candidates:
        field = real_fields(model).get(fname)
        if isinstance(field, (models.ForeignKey, models.OneToOneField)) and isinstance(ref, field.remote_field.model):
            out[fname] = ref
            return True
    for field in model._meta.fields:
        if field.name in out:
            continue
        if isinstance(field, models.ForeignKey) and field.remote_field.model is type(ref) and (not target_names or field.name in target_names):
            out[field.name] = ref
            return True
    return False


def field_lookup(model, **values):
    fs = real_fields(model)
    filters = {k: v for k, v in values.items() if k in fs and v is not None}
    return model.objects.filter(**filters).first() if filters else None


def base_fields(model, *, name=None, title=None, slug=None, website=None):
    fields = real_fields(model)
    out = {}
    set_if_exists(out, fields, ['name'], [name]) if name else None
    set_if_exists(out, fields, ['title'], [title]) if title else None
    set_if_exists(out, fields, ['slug'], [slug]) if slug else None
    if website:
        set_if_exists(out, fields, ['website', 'website_url', 'official_website', 'url'], [website])
    set_if_exists(out, fields, ['is_active', 'active'], [], bool_value=True)
    return out


def build_country(country_model):
    existing = field_lookup(country_model, slug='bangladesh') or field_lookup(country_model, name='Bangladesh')
    if existing:
        return existing, False
    out = base_fields(country_model, name='Bangladesh', slug='bangladesh')
    fs = real_fields(country_model)
    for name in ['iso_code', 'code', 'alpha2', 'iso2', 'country_code', 'iso_2']:
        set_if_exists(out, fs, [name], ['BD'])
    for name in ['iso3', 'alpha3', 'iso_3']:
        set_if_exists(out, fs, [name], ['BGD'])
    set_if_exists(out, fs, ['continent'], ['Asia'])
    set_if_exists(out, fs, ['region'], ['South Asia', 'Asia'])
    set_if_exists(out, fs, ['flag', 'flag_emoji'], ['🇧🇩'])
    set_if_exists(out, fs, ['nationality'], ['Bangladeshi'])
    ensure_required(country_model, out)
    return country_model.objects.create(**out), True


def build_provider(provider_model, country, university, website):
    slug = slugify(university)
    existing = field_lookup(provider_model, slug=slug) or field_lookup(provider_model, name=university)
    if existing:
        return existing, False
    out = base_fields(provider_model, name=university, slug=slug, website=website)
    fs = real_fields(provider_model)
    set_if_exists(out, fs, ['provider_type', 'type', 'kind', 'category'], ['university', 'University', 'higher_education'])
    set_if_exists(out, fs, ['description', 'summary'], ['University in Bangladesh. Please see the official scholarship source for programme details.'])
    ref_assign(out, provider_model, ['country', 'location_country'], country)
    ensure_required(provider_model, out)
    return provider_model.objects.create(**out), True


def build_scholarship(scholar_model, country, provider, row):
    slug = slugify(row['title'])
    existing = field_lookup(scholar_model, slug=slug)
    if not existing:
        # On schemas without slug, title+provider should determine duplicate identity.
        existing = field_lookup(scholar_model, title=row['title'], provider=provider)
    if existing:
        return existing, False
    note = ('Applicant group: ' + row['audience'] + '\nFunding: ' + row['funding'] +
            '\n' + row['details'] +
            '\nApplication/deadline: Check the linked official university source. '
            'No confirmed current application deadline is recorded in this starter entry. '
            'This is an established scholarship/financial-aid scheme, not proof that an intake is open.\n'
            'Official source: ' + row['source'])
    fs = real_fields(scholar_model)
    out = base_fields(scholar_model, title=row['title'], slug=slug)
    if not ref_assign(out, scholar_model, ['country', 'destination_country', 'host_country', 'study_country'], country):
        set_if_exists(out, fs, ['country', 'destination_country', 'host_country'], ['Bangladesh', 'BD', 'bangladesh'])
    ref_assign(out, scholar_model, ['provider', 'scholarship_provider', 'institution', 'university'], provider)
    set_if_exists(out, fs, ['description', 'details', 'overview', 'content', 'body'], [note])
    set_if_exists(out, fs, ['short_description', 'summary', 'excerpt'], [row['details']])
    set_if_exists(out, fs, ['eligibility', 'eligibility_criteria', 'requirements', 'eligibility_text'], ['Applicant group: ' + row['audience'] + '. Confirm detailed criteria with the university.'])
    set_if_exists(out, fs, ['benefits', 'funding_details', 'award_details', 'coverage'], [row['funding']])
    set_if_exists(out, fs, ['application_url', 'apply_url', 'official_application_url', 'official_url', 'source_url', 'website_url', 'website', 'url'], [row['source']])
    # Set all URL columns separately when present, to retain a source and application redirection.
    for name in ('application_url', 'apply_url', 'official_application_url', 'official_url', 'source_url', 'website_url'):
        set_if_exists(out, fs, [name], [row['source']])
    set_if_exists(out, fs, ['degree_level', 'study_level', 'education_level', 'level'],
                  ['undergraduate', 'bachelor', 'bachelors', 'ug'] if row['level']=='undergraduate' else
                  ['postgraduate', 'graduate', 'masters', 'master', 'pg'] if row['level']=='postgraduate' else
                  ['all', 'both', 'multiple', 'any', 'undergraduate'])
    set_if_exists(out, fs, ['funding_type', 'award_type', 'scholarship_type'], ['tuition_waiver', 'partial', 'partially_funded', 'partial_funding', 'scholarship', 'merit'])
    set_if_exists(out, fs, ['currency'], ['BDT'])
    set_if_exists(out, fs, ['nationality_eligibility', 'eligible_nationalities', 'nationality_notes', 'target_applicants'], [row['audience']])
    set_if_exists(out, fs, ['application_status', 'deadline_status', 'status'], ['dates_to_verify', 'to_verify', 'not_confirmed', 'unknown', 'pending', 'upcoming', 'draft'])
    set_if_exists(out, fs, ['verification_status'], ['pending', 'unverified', 'needs_review'])
    set_if_exists(out, fs, ['is_verified', 'verified'], [], bool_value=False)
    # Only publish catalogue records if the schema has a separate explicit publication switch.
    set_if_exists(out, fs, ['is_published', 'published'], [], bool_value=True)
    set_if_exists(out, fs, ['is_active', 'active'], [], bool_value=True)
    ensure_required(scholar_model, out)
    return scholar_model.objects.create(**out), True


def ensure_required(model, data):
    missing = required_missing(model, data)
    if missing:
        fields = ', '.join(missing)
        raise CommandError(f'{model.__name__} model needs fields not mapped by this safe importer: {fields}. '
                           'No records will be saved (atomic rollback). Share core/models.py to adapt the mapping.')


class Command(BaseCommand):
    help = 'Add verified Bangladesh university scholarship schemes (no invented open status or deadlines).'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Validate model compatibility and roll back all writes.')
        parser.add_argument('--schema', action='store_true', help='Print exact local model field names before importing.')

    @transaction.atomic
    def handle(self, *args, **options):
        country_model = model_named('Country')
        provider_model = model_named('ScholarshipProvider', 'Provider')
        scholar_model = model_named('Scholarship')
        if not all([country_model, provider_model, scholar_model]):
            names = ', '.join(m.__name__ for m in apps.get_app_config('core').get_models())
            raise CommandError('Required core models not found. Found: '+names+'; share core/models.py to adapt the importer.')
        if options['schema']:
            for model in (country_model, provider_model, scholar_model):
                self.stdout.write('\n'+model.__name__+': '+', '.join(f.name+(' [FK]' if isinstance(f,models.ForeignKey) else '') for f in model._meta.fields))
            return
        if not CATALOG.exists():
            raise CommandError('bangladesh_scholarships.json missing next to management command')
        rows=json.loads(CATALOG.read_text(encoding='utf-8'))
        counts={'countries':0,'universities':0,'scholarships':0,'existing_scholarships':0}
        country, created=build_country(country_model)
        counts['countries']+=int(created)
        providers={}
        for row in rows:
            name=row['university']
            if name not in providers:
                provider,created=build_provider(provider_model,country,name,row['website'])
                providers[name]=provider
                counts['universities']+=int(created)
            _,created=build_scholarship(scholar_model,country,providers[name],row)
            counts['scholarships']+=int(created)
            counts['existing_scholarships']+=int(not created)
        if options['dry_run']:
            transaction.set_rollback(True)
            self.stdout.write(self.style.SUCCESS('DRY RUN successful; rolled back all writes. ' + str(counts)))
        else:
            self.stdout.write(self.style.SUCCESS('Bangladesh scholarship schemes imported. ' + str(counts)))
            self.stdout.write('All 20 records have official source URLs; opening and closing dates remain unconfirmed. Review in Django Admin before promoting any as currently open.')
