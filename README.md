# CampusConnect

CampusConnect is a Django REST Framework placement portal for students, recruiters, and college TPOs.

## Tech stack

- Python and Django
- Django REST Framework
- Simple JWT authentication
- SQLite for local development

## Current features

- Student registration using an active college email domain
- Email OTP verification
- Recruiter registration linked to a college
- TPO approval of verified recruiter accounts
- JWT login (student and recruiter accounts must verify email first)
- College-scoped placement drive listing and creation
- Student eligibility checks when applying to a drive
- One application per student per drive
- Application status workflow: Applied, Shortlisted, Rejected, Selected
- Django admin management for colleges, users, drives, and applications

## Project apps

- `accounts`: custom user, authentication, registration, OTP, recruiter approval
- `colleges`: college records and allowed email domains
- `drives`: placement drive records and APIs
- `application`: student applications and status workflow

Student, recruiter, and TPO are roles in the custom User model; they do not need separate Django apps.

## Local setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Apply migrations:

   ```bash
   python manage.py migrate
   ```

4. Create a Django admin account:

   ```bash
   python manage.py createsuperuser
   ```

5. Run the development server:

   ```bash
   python manage.py runserver
   ```

During local development, OTP emails are printed in the terminal using Django's console email backend. Add a College record in Django admin before student registration. Create a TPO user with role `tpo` and associate it with that College.

The helper command `python manage.py create_tpo` creates a TPO for the college named `JMIT`.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/accounts/register/student/` | Register a student |
| POST | `/api/accounts/register/recruiter/` | Register a recruiter with a college ID |
| POST | `/api/accounts/verify-otp/` | Verify student or recruiter email |
| POST | `/api/accounts/login/` | Obtain JWT access and refresh tokens |
| POST | `/api/accounts/token/refresh/` | Refresh JWT access token |
| GET | `/api/accounts/student/profile/` | View own student profile |
| GET | `/api/accounts/recruiters/pending/` | TPO: list verified pending recruiters |
| POST | `/api/accounts/recruiters/<id>/approve/` | TPO: approve a recruiter |
| GET, POST | `/api/drives/` | List college drives or create a drive as an approved recruiter |
| GET, POST | `/api/applications/` | View applications by role or apply as a student |
| PATCH | `/api/applications/<id>/status/` | Recruiter updates an application status |

Authenticated endpoints require:

```
Authorization: Bearer <access_token>
```

## Important deployment settings

Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and `DJANGO_ALLOWED_HOSTS` in the deployment environment. Configure SMTP through `DJANGO_EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`, and `EMAIL_HOST_PASSWORD`. Do not commit production secrets.

## Run tests

```bash
python manage.py test
```

The project is under active development. Run migrations and tests locally before deploying.
