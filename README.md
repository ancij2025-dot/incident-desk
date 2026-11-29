# Incident Desk — portfolio et gestion sécurisée d’incidents

Projet Django pour le cours Introduction à la sécurité des applications. L’application comprend un portfolio CV public et un espace privé de gestion d’incidents.

**Fonctionnalités réalisées :** accueil CV interactif en français, filtres et thème clair/sombre, création et consultation de signalements, gravité et statut, séparation des données par propriétaire, accès administrateur, suppression réservée à l’admin, journal d’audit, limitation des connexions, comptes du cours par seed privé et tests de sécurité.

![Incident Desk workspace](docs/images/workspace.png)

## What you need

- Python 3.12 or 3.13 (the course/CI target is 3.12).
- Git; Docker Desktop/Engine with Compose for local PostgreSQL.
- A personal GitHub account. Deployment also requires a personal Vercel Hobby account and an isolated hosted PostgreSQL database, for example a free Neon database.
- No frontend package manager or JavaScript build tool is required.

Work **inside this folder**: the one containing manage.py. If using the downloadable ZIP, extract it first. This repository should contain Incident Desk only, not the deliberately vulnerable course lab apps.

## 1. Créer l’environnement Python

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On Windows you may keep using `.\.venv\Scripts\python.exe` wherever this guide says `python`; activation is optional.

## 2. Configurer l’environnement local

Copy .env.example to .env in your editor/file manager. Generate a private local key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Paste it into DJANGO_SECRET_KEY in .env. Keep the local settings module and database URL from the example. .env is ignored by Git. Do not put this key in a screenshot, report or GitHub commit. If omitted locally, a temporary key is generated and restarts invalidate sessions.

Start the database:

```bash
docker compose up -d --wait db
python manage.py migrate
```

Le compte administrateur et le compte utilisateur du cours sont créés par une commande idempotente. Les mots de passe sont demandés sans affichage et ne sont jamais écrits dans le code ou les journaux :

```powershell
python -c "import getpass,os; os.environ['SEED_USER_PASSWORD']=getpass.getpass('Mot de passe utilisateur : '); os.environ['SEED_ADMIN_PASSWORD']=getpass.getpass('Mot de passe administrateur : '); from django.core.management import call_command; call_command('seed_course_accounts')"
```

La commande conserve les mots de passe des comptes déjà créés. Les variables ne sont conservées que dans le processus; ne les inscrivez pas dans un fichier versionné. À défaut, créez un superutilisateur manuel:

```powershell
python manage.py createsuperuser
```

Puis lancez le serveur:

```powershell
python manage.py runserver 127.0.0.1:8000
```

The database is exposed only on **127.0.0.1:55432**, to reduce clashes with existing PostgreSQL installations. Its fixed password is for local Docker development only, never a hosted database. If the port is occupied, change compose.yml and DATABASE_URL together; do not stop an unrelated service.

Open http://127.0.0.1:8000. The homepage is the public CV. Sign in from the menu, visit Incidents, create a synthetic report and view it. The seeded administrator can access Administration and delete reports; normal users cannot.

In the application interface, normal users see only their own reports; administrators can see the global register. User and administrator accounts are set through the private seed command; public registration is disabled.

Optional local sample records (in another terminal with the same environment):

```bash
python manage.py seed_incidents --username YOUR_REPORTER_USERNAME
```

This command creates two synthetic records once, creates no accounts/passwords, and refuses production settings. Replace the username placeholder. Public deployments must not use shared demo passwords.

## 3. Try the workflow

1. Sign in as your reporter.
2. Create an incident with a title and description using synthetic information.
3. Open the report from the register.
4. Create a second normal user through admin; verify their register does not show the first reporter's incident.
5. Try the first report's URL as the second user: the expected result is 404.
6. Log out using the button, which submits a CSRF-protected POST.

Controls include Django password hashing and database sessions, session rotation, CSRF-protected POSTs, ORM-bound queries, template autoescaping, owner-scoped queries, input limits, private-page no-store headers, CSP/security headers, server-side role checks, audit events and login throttling.

This project is a course demonstration, not a production security certification. Do not use real incidents or personal/sensitive data.

## 4. Run tests

Fast, isolated tests (in-memory SQLite, no Docker needed):

```bash
python manage.py test --settings=config.settings.test
python manage.py makemigrations --check --dry-run --settings=config.settings.test
```

Current code includes SQLite tests for owner privacy, admin-only deletion, CSRF, audit records, login rate limits, secure seed behavior and CV privacy.

PostgreSQL integration tests (local database running):

```bash
python manage.py test --settings=config.settings.ci
```

PostgreSQL test credentials need permission to create/drop a disposable test database; the local course DB user has this. Never run tests against production. `test` and `ci` settings intentionally use fast MD5 hashes only to speed isolated tests; they must never be selected for a deployment. Local/production use Django's normal password hashers.

`.github/workflows/tests.yml` runs both test variants. GitHub Actions also includes CodeQL, dependency audit and secret scanning; the manual ZAP baseline workflow requires your own `APP_URL` secret.

## 5. Publish your code to GitHub

Use the instructor's GitHub template when available, or create an empty personal repository and follow [docs/GITHUB.md](docs/GITHUB.md). Review `git status` before the first commit. `.venv`, `.env`, database files and generated staticfiles must not be uploaded.

## 6. Deploy

Follow [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). The app is configured for Vercel's native Django detection, not a Docker deployment. Use hosted PostgreSQL; a local SQLite file cannot persist application writes on Vercel. Migrations and initial administrator creation are explicit operations; they never run on HTTP requests or automatically in the build.

Pour présenter le travail, consulter [docs/PRESENTATION.md](docs/PRESENTATION.md). Les captures et scans distants doivent être réalisés après création de votre dépôt GitHub et déploiement personnel; ce dépôt de travail ne contient pas encore d’URL publique.

## Project map

| Path | Purpose |
|---|---|
| config/settings/ | Local, production and isolated test settings |
| data/cv.py | Données publiques du CV (sans téléphone ni âge) |
| incidents/models.py | Signalements, journal d’audit, tentatives de connexion |
| incidents/forms.py | Explicit editable fields and validation |
| incidents/views.py | CV public, signalements privés, suppression admin |
| incidents/tests/ | Behavior, ownership, CSRF, sessions and deployment config tests |
| templates/ and static/ | Server-rendered pages and local CSS |
| docs/ | GitHub, deployment, teaching milestones, threat-model scaffold and validation |

For local shutdown use `docker compose stop`. Restart with `docker compose up -d --wait db`. `docker compose down` removes containers while retaining the database volume. **`docker compose down -v` deletes this project's database**, including accounts and reports: use it only for an intentional reset.

## Optional deliberate-flaw challenge

The added [SQL injection challenge](exercises/sql-injection/README.md) runs only under isolated local security_lab settings with a disposable synthetic SQLite database. It is absent from normal app routes and forbidden on Vercel. Students use ZAP/manual requests, repair the query and pass an explicit five-test hardening gate. The regular test workflow deliberately does not grade this opt-in challenge unless its job is added. The instructor keeps the solution guide and an independent test copy for assessment.
