# CampusConnect

CampusConnect is a full-stack college placement management platform connecting students, recruiters, and Training & Placement Officers (TPOs).

## Technology

**Backend:** Python, Django, Django REST Framework, Simple JWT, SQLite  
**Frontend:** React, TypeScript, Vite, React Router, Lucide icons  
**Styling:** Responsive custom design system (no UI template dependency)

## Product areas

### Student portal
- College email registration and OTP verification
- Secure JWT login
- Academic profile management (roll number, branch, CGPA, backlogs)
- Resume upload (PDF, DOC or DOCX up to 5 MB) with permission-checked downloads
- Resume upload (PDF, DOC or DOCX up to 5 MB) with permission-checked downloads
- Browse active placement drives from the student's college
- Eligibility validation before applying
- One application per student per drive
- Application status tracking

### Recruiter portal
- Recruiter registration and email verification
- TPO approval before recruiter access is enabled
- Create, view, close and reopen placement drives
- View applicants and their academic details
- Move applications through Applied, Shortlisted, Selected and Rejected states

### TPO portal
- College-level placement dashboard
- Approve verified recruiter accounts
- View college student directory
- View and manage college placement drives
- Monitor applications and placement outcomes

## Project structure

- `accounts/`: custom user, roles, registration, OTP, profile and approval APIs
- `colleges/`: college records and email domains
- `drives/`: placement drive models and APIs
- `application/`: student applications and status workflow
- `campus/`: Django project configuration and dashboard APIs
- `frontend/`: React + TypeScript application

Student, recruiter and TPO are roles in the custom user model, not separate Django apps.

## Run locally

### 1. Backend

Create and activate a Python virtual environment, then run:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The development email backend prints OTP messages in the terminal. Add a College record in Django admin before registering students. Create a TPO user and associate it with the same College.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). Vite proxies `/api` requests to Django at `http://127.0.0.1:8000`.

For a different backend URL, create `frontend/.env` based on `.env.example` and set `VITE_API_URL`.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/accounts/colleges/` | Active colleges for registration |
| POST | `/api/accounts/register/student/` | Student registration |
| POST | `/api/accounts/register/recruiter/` | Recruiter registration |
| POST | `/api/accounts/verify-otp/` | Verify student/recruiter email |
| POST | `/api/accounts/resend-otp/` | Resend a verification code (60-second cooldown) |
| POST | `/api/accounts/login/` | Obtain JWT tokens |
| GET | `/api/accounts/me/` | Current authenticated user |
| GET, PATCH | `/api/accounts/student/profile/` | View/update academic profile |
| GET | `/api/accounts/recruiters/pending/` | TPO: verified pending recruiters |
| POST | `/api/accounts/recruiters/<id>/approve/` | TPO: approve recruiter |
| GET | `/api/accounts/students/` | TPO: college student directory |
| GET | `/api/accounts/students/<id>/resume/` | Secure resume download for the student, their TPO, or an approved recruiter with an application |
| GET | `/api/accounts/students/<id>/resume/` | Download a resume when authorized as the student, their TPO, or an approved recruiter with an application |
| GET, POST | `/api/drives/` | List or create placement drives |
| GET, PATCH | `/api/drives/<id>/` | View or update a drive without deleting its application history |
| GET, POST | `/api/applications/` | List applications or apply |
| PATCH | `/api/applications/<id>/status/` | Recruiter: update application status |
| GET | `/api/dashboard/tpo/` | TPO dashboard metrics |
| GET | `/api/dashboard/recruiter/` | Recruiter dashboard metrics |

Authenticated API calls use:

```
Authorization: Bearer <access_token>
```

## Configuration for deployment

Set environment variables instead of committing secrets:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`
- `CORS_ALLOWED_ORIGINS`
- `DJANGO_EMAIL_BACKEND`
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`
- `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`
- `DEFAULT_FROM_EMAIL`

For production, configure a real email provider, HTTPS, a production database, private file storage for resumes, static asset hosting and secure token storage. The current browser frontend stores JWT tokens in local storage; consider an HttpOnly-cookie authentication design before handling sensitive production traffic.

## Quality checks

Backend:

```bash
python manage.py check
python manage.py test
```

Frontend:

```bash
cd frontend
npm run build
```

GitHub Actions runs backend checks/tests and builds the frontend on pushes and pull requests.
