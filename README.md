# Team Nova — AI Resume & Interview Preparation Platform

A Django-powered career preparation web app based on the Team Nova project presentation. Includes account registration/login, resume-to-job-description ATS estimate, role-based mock interview practice, browser speech input, answer feedback, and a personal progress dashboard.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ and create an account.

## Included features

- Responsive dark-first UI with light/dark toggle.
- Account registration, login, logout and per-user history.
- PDF, DOCX and TXT resume extraction.
- Job-description keyword coverage and missing-term analysis with practical suggestions.
- Role-based question bank (Software Developer, Data Analyst, Python Developer, General).
- Voice-to-text interview answers where supported by the browser; typing always remains available.
- Transparent rubric-based answer feedback and saved scores.
- Dashboard with latest resume and interview activity.
- SQLite for local development; PostgreSQL via `DATABASE_URL` for production.

## Important product notes

- The ATS percentage is an estimate based on extracted text, keyword overlap and common resume sections. It is not an employer ATS result and does not guarantee selection.
- Interview evaluation currently uses a deterministic practice rubric. It is not represented as a live human-equivalent AI interviewer. To enable model-generated questions and coaching, integrate an AI provider server-side and store its API key in environment variables. Never expose provider keys in browser JavaScript.
- Browser speech recognition availability varies by browser, operating system and microphone permission. Typed answers are supported as a fallback.
- Do not upload sensitive personal documents to an untrusted deployment. Add a retention/deletion policy, rate limiting, file malware scanning, privacy notice, consent, monitoring and backups before public production launch.

## Public deployment (Render example)

1. Push this folder to a GitHub repository.
2. Create a Render account and choose **New + → Blueprint**, then connect the repository. `render.yaml` defines the web service.
3. Configure a managed PostgreSQL database and set `DATABASE_URL` in the web service environment.
4. Set a strong `DJANGO_SECRET_KEY`, production `ALLOWED_HOSTS`, and `DEBUG=False`.
5. Deploy, then open the public `onrender.com` URL. Add a custom domain and HTTPS in the hosting dashboard if desired.
6. Run a smoke test: registration, login, resume upload, ATS report, interview answer submission, dashboard, logout, and mobile layout.

This repository is deployment-ready scaffolding, not a live hosted service. Public access requires a hosting account, production database, environment configuration and deployment. A deployment URL is only real after the host confirms a successful release.
