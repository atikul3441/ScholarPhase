# ScholarPhase — Django Scholarship Explorer

**Academic demonstration project** · Python / Django / HTML / CSS / JavaScript / Bootstrap · ScholarPhase navy `#062450` and cyan `#00B7B0` branding.

> **Important:** The 81 seeded scholarship entries in 36 destinations are an *illustrative curated starter catalogue*, not all scholarships in the world, and not a live feed. Application windows change and can vary by nationality, university, course and intake. Only the opening/closing dates explicitly marked confirmed in the database should show as such. An admin must check each programme's official site before declaring it verified. Do not use example CGPA/IELTS/research score thresholds as the official eligibility rules.

## 1 — What is included

- Modern responsive landing page featuring the **exact user-supplied ScholarPhase wordmark/tagline** (cropped to remove empty white margins, otherwise unchanged).
- Country explorer with **England, Scotland, Wales, Northern Ireland** separated; plus other destinations.
- Individual country views and provider/university views (one university can own multiple scholarships).
- Search by title, country, university and academic keyword; filter by country, degree, funding and application status.
- Scholarship details: academic level, funding, provider, linked universities, official source, dates, generic planning tips, document requirements, verification status and eligibility entry point.
- Guest eligibility: inspect scholarship rules without account; **guest assessment histories are not saved**.
- Student sign up/log in/logout, profile, education history and language qualifications (IELTS etc.).
- Scoring: explainable rule-by-rule readiness score with information coverage, gap explanations and action prompts. **Not probability of success, not an admissions decision.**
- Saved scholarships, profile-driven recommendations, 3-way scholarship comparison, documents checklist, calendar, confirmed deadline list and in-app notifications.
- Separate `staff/` overview + the Django admin backend (`django-admin/`) for scholarship records, deadlines, verification decisions and audit logs.
- Basic privacy-conscious analytics events: aggregate detail-page views; no IP addresses or free-text searches retained in `analytics_events`.
- Language picker with initial **English/বাংলা interface label translations**. Scholarship descriptions remain in their source language. For full localization, translate every template and database description, add server-side locale files and test both locales.

### Feature coverage (your 24 requirements)

| # | Requirement | Where to find it | State |
|---|---|---|---|
| 1 | Registration & login | `/signup/`, `/login/` | Working |
| 2 | Student profile | `/dashboard/profile/` | Working |
| 3 | Search engine | `/scholarships/` | Working |
| 4 | Advanced filters | search/filter sidebar | Working basic filters; add more course/subject facets later |
| 5 | Scholarship listings | `/scholarships/` | Working with seed |
| 6 | Scholarship details | `/scholarships/<slug>/` | Working |
| 7 | Eligibility checker | detail > Check eligibility | Working on entered rules |
| 8 | Eligibility gap analysis | result page, requirement breakdown | Working for recorded conditions |
| 9 | Improvement suggestions | result page | Working rule-based suggestions |
| 10 | Alternatives | eligibility result page | Working same-country alternatives; ranking can be improved |
| 11 | Upcoming scholarship section | `/upcoming/` | Working for confirmed deadlines |
| 12 | Deadline tracker | dashboard, calendar | Working for confirmed dates |
| 13 | Bookmarks | student scholarship detail page | Working |
| 14 | Comparison | `/compare/` | Working (up to 3) |
| 15 | Official application redirect | detail page | Working |
| 16 | Admin dashboard | `/staff/`, `/django-admin/` | Working with manually controlled verification |
| 17 | Scholarship match score | eligibility result + recommendations | Demonstration scoring, NOT admission odds |
| 18 | Smart recommendations | `/dashboard/recommendations/` | Working rule-based MVP, no AI model |
| 19 | Deadline notifications | `/dashboard/notifications/` | Automatic on login, dashboard visits, new saves and preference updates; no email/push |
| 20 | Documents checklist | `/dashboard/documents/` | Working per scholarship |
| 21 | Scholarship calendar | `/calendar/` | Working monthly calendar |
| 22 | Country explorer | `/countries/` and country pages | Working |
| 23 | Verification status | scholarship details and staff verification | Working manual workflow |
| 24 | Multilingual interface | EN/বাংলা navigation selector | Partial starter UI; full content localization is future work |

## 2 — Install Python and VS Code

1. Install **Python 3.11, 3.12 or 3.13** from [python.org](https://www.python.org/downloads/). On Windows check **Add Python to PATH** during installation.
2. Install [Visual Studio Code](https://code.visualstudio.com/) and the official **Python** extension by Microsoft.
3. Extract `ScholarPhase_Project.zip`. Do not delete the project folders or the logo under `static/img/`.
4. In VS Code: **File → Open Folder → ScholarPhase_Project**.
5. In VS Code: **Terminal → New Terminal**. Type commands below in the opened project root folder, which contains `manage.py`.

## 3 — Create and activate a Python virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell refuses activation, run `Set-ExecutionPolicy -Scope Process RemoteSigned` in that terminal, then retry activation. Or use Windows Command Prompt:

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

**Mac / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Select the interpreter in VS Code: `Ctrl+Shift+P` (Mac: `Cmd+Shift+P`) → **Python: Select Interpreter** → select the `.venv` interpreter.

## 4 — Install Django

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m django --version
```

`requirements.txt` targets Django **5.2.x LTS**. Internet access is required for installation, the hosted Bootstrap/icons fonts and Google fonts. Locally stored CSS/JS/logo will still load without CDNs, but some Bootstrap behavior and icons will not work offline until you vendor those libraries.

## 5 — Set up your database (first run)

The default is **SQLite**. You do not need MySQL or PostgreSQL for the university demonstration.

```bash
python manage.py makemigrations core
python manage.py migrate
```

- `makemigrations` converts `core/models.py` to Django migration files.
- `migrate` creates the tables, foreign keys and Django's own auth/session tables in `db.sqlite3`.
- Keep the generated `core/migrations/0001_initial.py` in version control. **Do not** delete migrations or change `AUTH_USER_MODEL` after the database contains users.

## 6 — Load starter scholarship records

```bash
python manage.py seed_scholarships
```

Expected catalogue: **81 scholarship entries, 36 destinations** (including Europe as a multi-country destination). The command is repeatable. It seeds a very small set of source-backed opening/closing dates and leaves other dates unconfirmed. The initial scholarship **source-verification workflow is pending** until the staff review verifies an individual record.

Edit `core/management/commands/seed_scholarships.py` to add or remove starter entries. For normal ongoing administration, use the Django admin UI rather than changing source code.

## 7 — Create the administrator (never through public sign-up)

```bash
python manage.py createsuperuser
```

Enter a username, email and a strong password. That account has admin permissions because it is a Django superuser. Ordinary public registration only creates the role `student`.

## 8 — Start the web server

```bash
python manage.py runserver
```

Open your browser:

| Address | Purpose |
|---|---|
| `http://127.0.0.1:8000/` | ScholarPhase landing page |
| `http://127.0.0.1:8000/scholarships/` | Scholarship directory |
| `http://127.0.0.1:8000/countries/` | All destinations |
| `http://127.0.0.1:8000/countries/england/` | England separately |
| `http://127.0.0.1:8000/compare/` | Compare up to 3 scholarships |
| `http://127.0.0.1:8000/calendar/` | Scholarship deadlines calendar |
| `http://127.0.0.1:8000/signup/` | New student |
| `http://127.0.0.1:8000/dashboard/` | Student dashboard after login |
| `http://127.0.0.1:8000/staff/` | Staff-only dashboard |
| `http://127.0.0.1:8000/django-admin/` | Admin data management |

The server stops with `Ctrl+C` in the terminal. Re-run `python manage.py runserver` to start it again.

## 9 — Walk through it as a guest

1. Open home page; search `Oxford` in the hero search box.
2. Open **Countries → England** and see the separate England scholarship directory.
3. Select **University of Oxford** from the country page; see multiple programmes linked to Oxford.
4. Open a scholarship and select **Check my eligibility**.
5. Enter example CGPA `3.65`, scale `4`, IELTS `7.0`, work experience `2`, publication count `1`.
6. Read the **scored conditions, known information coverage and improvement notes**.
7. As a guest, the assessment page is rendered, but the `eligibility_assessments` and `eligibility_assessment_items` DB tables are not written for the guest.

## 10 — Walk through it as a student

1. Visit `/signup/` and register.
2. Visit **Dashboard → My profile**. Add nationality, CGPA/scale, qualifications, language test scores and publications.
3. Browse the scholarship list and open an item. Choose **Save scholarship**.
4. Return to the dashboard; saved opportunities appear.
5. Run an eligibility check while logged in; its result is saved to your assessment history.
6. Check **Recommendations** for a rule-based shortlist and **Documents** to mark readiness tasks complete.
7. Enable notifications and choose days before a deadline; reminders generate automatically on login, dashboard visits, scholarship saves and preference updates. No terminal command is required for this on-site feature.

## 11 — Automatic deadline reminders (updated)

ScholarPhase automatically generates **on-site reminders for signed-in students**, with no separate terminal command:

1. After a successful login (including login redirects), the site checks saved scholarships.
2. When a student opens `/dashboard/` or `/dashboard/notifications/`, the check runs again (useful if a deadline changed after login).
3. Saving a scholarship or changing notification preferences immediately rechecks upcoming deadlines.
4. Only **published scholarships with confirmed closing dates** from today through the student's chosen `days_before` window (default: 14 days) qualify.
5. New notifications appear in the top-navigation bell, student dashboard banner, unread count, and `/dashboard/notifications/` inbox.
6. Each closing date is notified only once per student: repeated login/page refresh will **not** create duplicates.
7. Guests and administrators do not receive student reminders. Disabled notification preferences are respected.

**Example:** With 14-day reminders enabled, if you saved a scholarship whose confirmed closing date is 10 days away, your next login will show a notification. If its closing date is 30 days away, it will only appear when the date enters your 14-day window on a later visit.

This is a request-triggered, **in-app** system, not an always-on scheduler. Nothing runs when the student is offline. Optional batch generation is still available:

```bash
python manage.py generate_reminders
```

For real deployments that need reminders created while users are offline, use a scheduled task (cron, Task Scheduler, Celery Beat). Email or browser push notifications additionally require their own opt-in delivery integration.

### Update your existing Mac project without losing data

If upgrading an existing ScholarPhase installation, **keep your existing `db.sqlite3`, `.venv/`, `core/migrations/` and student data**. You only need to replace the changed source files, and add `core/reminders.py`. There are no model/database changes, so no new migrations are required for this update.

After copying the updated files, stop the running server with `Control-C`, then run:

```bash
python manage.py check
python manage.py test core
python manage.py runserver
```

To test: save a scholarship with a **confirmed** closing date within 14 days, log out, then log in. Look for the bell badge and dashboard banner. Refresh or sign in again to ensure you don't receive duplicate notifications. You can change the reminder window on the Notifications page.

## 12 — Admin operations

1. Sign in with the superuser created in step 7; choose **Dashboard** to reach `/staff/`.
2. Select **Open Django admin** to add countries, universities, scholarships, dates, eligibility rules and documents.
3. To enter a scholarship, create its `Country` and `ScholarshipProvider` first; create the scholarship and enter a trusted **official HTTPS URL**.
4. Add a `ScholarshipDeadline` with `is_confirmed=True` **only if the date was checked against an official source** and add that source URL. If unknown, leave the date blank/no record.
5. Update the `ScholarshipEligibilityRule` only from a programme's current written rules. Set `is_officially_verified=True` only after reviewing exact thresholds and nationality conditions.
6. Use the staff verification queue to record the last verification decision. It creates an immutable verification event and audit record.
7. `ScholarshipProvider` can have multiple `Scholarship` records automatically; `participating_universities` also supports a joint award linked to several universities.
8. For accurate current information, review scholarship official URLs at least monthly, and more often near application season.

## 13 — How the eligibility checker works

Python logic is in `core/services.py`; the form is in `core/forms.py` and the result UI in `templates/core/eligibility.html`.

The checker evaluates **only criteria with thresholds saved on the chosen scholarship's rule**. It can compare normalized CGPA to a 4.0 scale, IELTS, work experience, publications, age and eligible nationalities. Each criterion is `met`, `gap` or `unknown`. A missing answer is `unknown`, not a fail and not a pass.

- CGPA weight: 30; IELTS: 15; work: 15; publications: 10; age: 10; nationality: 20. Only configured criteria count in that scholarship's denominator.
- **Readiness score** = 100 × weights of met criteria ÷ weights of all configured criteria.
- **Information coverage** = 100 × weights of answered criteria ÷ weights of all configured criteria.
- If no recorded numerical threshold exists, show **no numerical score**, not fabricated eligibility.
- The first seed includes **explicitly non-official illustrative numerical rules** for a few scholarships so the academic demo can display the feature. These are not published award standards and must be validated before any real-world use.
- A score of 100/100 merely means all *entered rules* were met; it does **not** predict selection or admissions. Real eligibility often includes essays, references, reputation, program fit, citizenship conditions and institute decisions.

## 14 — Where the code lives

```text
ScholarPhase_Project/
├── manage.py                       Django command entry
├── requirements.txt               Python dependencies
├── scholarphase/
│   ├── settings.py                 SQLite, apps, templates, security settings
│   ├── urls.py                     Project URL routing
│   ├── wsgi.py / asgi.py            Deployment entry points
├── core/
│   ├── models.py                   Your 21 database entities
│   ├── views.py                    Main backend request handlers
│   ├── forms.py                    Registration, profile, eligibility forms
│   ├── services.py                 Explainable scoring algorithm
│   ├── admin.py                    Django admin table management
│   ├── urls.py                     Website routes
│   ├── tests.py                    Django automated tests
│   └── management/commands/
│       ├── seed_scholarships.py     Curated starter data
│       └── generate_reminders.py    On-site reminder generator
├── templates/
│   ├── core/                       All student, public and admin HTML screens
│   └── registration/               Login and sign-up templates
├── static/
│   ├── css/site.css                Navy/cyan design tokens and responsive styles
│   ├── js/site.js                  Calendar and EN/বাংলা UI label switch
│   └── img/                        Your ScholarPhase logo
└── preview/                        Optional static frontend preview
```

## 15 — Database relationships (your exact 21 entities)

1. `users` — custom Django auth user, student/admin roles and account state.
2. `student_profiles` — student nationality, grades, work, research count.
3. `education_records` — multiple qualifications per student.
4. `language_qualifications` — multiple language tests per student.
5. `countries` — country/destination reference and flags.
6. `scholarship_providers` — universities, governments, foundations and organizations.
7. `scholarships` — main programme, destination, provider, URLs, funding and degree.
8. `scholarship_eligibility_rules` — condition thresholds and verified status.
9. `scholarship_subjects` — multiple subjects per scholarship.
10. `scholarship_documents` — required document types.
11. `eligibility_assessments` — logged-in student assessment record.
12. `eligibility_assessment_items` — each criterion's explanation, met/gap/unknown.
13. `scholarship_recommendations` — matched scholarships and scores for students.
14. `saved_scholarships` — student bookmarks.
15. `scholarship_deadlines` — opening, closing and other source-backed dates.
16. `notification_preferences` — student reminder preference.
17. `notifications` — in-app message records.
18. `document_checklists` — per-student document preparation states.
19. `scholarship_verifications` — human reviewer decisions and dates.
20. `admin_audit_logs` — admin verification actions.
21. `analytics_events` — privacy-conscious event type, date and scholarship; not IP/user identity.

Django creates some **additional internal tables** for authentication, permissions and migrations, plus a join table for participating universities. That is expected.

## 16 — How to edit the website in VS Code

- **Change home heading or sections:** `templates/core/home.html`
- **Change theme:** search `--navy`, `--cyan` in `static/css/site.css`. Keep the logo artwork unchanged.
- **Change navigation and footer:** `templates/core/base.html`
- **Add profile fields or change schema:** `core/models.py` then `python manage.py makemigrations core` and `python manage.py migrate`
- **Add eligibility rules or change scoring:** `core/services.py`; add corresponding tests.
- **Edit scholarship sources/records:** Django Admin, not source code, after first seed.
- **Add another language:** extend dictionaries in `static/js/site.js` for UI labels; for full coverage adopt Django gettext, translated fields and a localization review process.

## 17 — Tests & troubleshooting

```bash
python manage.py check
python manage.py test core
```

Important test cases included: public access, guest assessment not stored, student assessment saved, uncertain score coverage, confirmed date status, save, staff isolation and role integrity.

**`ModuleNotFoundError: No module named django`** → activate `.venv` and install `requirements.txt`.

**`no such table: users` / missing tables** → run `python manage.py makemigrations core` then `python manage.py migrate`. Do this before creating the superuser.

**`NoReverseMatch` / template error** → check `core/urls.py` route names and original template tags. Avoid manually copying templates outside the project structure.

**No scholarship results** → run `python manage.py seed_scholarships` again.

**Logo missing** → make sure `static/img/scholarphase-logo.png` is present and `STATICFILES_DIRS` in settings matches.

**Bootstrap icons missing** → internet may be blocking CDN; download and self-host Bootstrap CSS, Bootstrap JS and Bootstrap Icons in `static/vendor/` for offline use.

**Port 8000 already used** → run `python manage.py runserver 8001` and use `http://127.0.0.1:8001/`.

## 18 — Before publishing online

This project ships in **development mode** to make your university demo easy to run. Do **not** use the default dev secret key on the public internet. Configure strong environment-managed secrets, `DEBUG=0`, `ALLOWED_HOSTS`, production static hosting, HTTPS, secure cookies, a supported database such as PostgreSQL, migrations, database backups, anti-spam/rate limiting, privacy consent and data deletion policy. Consider an email verification flow for real user accounts. Use a job scheduler for reminders. Most importantly, institute a rigorous scholarship sourcing and re-verification process. You do **not** need a commercial scholarship API to build and demo the assignment; a verified admin-managed database is enough to start, but it will not update itself.

## 19 — Source-backed date references (checked 17 November 2026)

- Chevening: `https://www.chevening.org/scholarships/application-timeline/` — Aug 4–Oct 6, 2026, for 2027–28 intake; currently **closed**.
- ETH ESOP: `https://ethz.ch/students/en/studies/financial/scholarships/excellencescholarship.html` — Nov 1–30, 2026, for 2027 start.
- France Excellence Eiffel: `https://www.campusfrance.org/en/actu/call-for-france-excellence-eiffel-applications-2027` — central institutional deadline Jan 8, 2027; students must contact universities **earlier**.
- GREAT Scholarships: `https://study-uk.britishcouncil.org/scholarships-funding/great-scholarships` — 2026–27 opportunities vary by university.
- Erasmus Mundus: `https://erasmus-plus.ec.europa.eu/opportunities/individuals/students/erasmus-mundus-joint-masters` — each programme sets its own deadlines and requirements.
- Oxford Clarendon: `https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon/applicants` — course-dependent Dec/Jan deadlines, not a universal single day.
- DAAD: `https://www.daad.de/en/studying-in-germany/scholarships/daad-scholarships/` — check each course/call.
- Australia Awards: `https://www.dfat.gov.au/people-to-people/australia-awards/australia-awards-scholarships-opening-and-closing-dates` — date & nationality dependent; do not extrapolate.
- GKS: `https://www.studyinkorea.go.kr/en/plan/scholarship.do` — different embassy/university tracks and cycles.

For other programme records, review the corresponding `official_url` in the admin panel: existence of an official programme page does not prove its current round is open.

---

**Academic project takeaway:** ScholarPhase works without a scholarship API by maintaining its own structured and manually verified database. This is enough for grading and a believable demonstration; production-scale global coverage would require research, automated checks and regular editorial maintenance.
